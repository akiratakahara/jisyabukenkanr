from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Lease, Task, Unit


def sync_unit_status_on_lease(lease):
    """
    Lease保存時にUnitステータスを同期する関数
    is_active=True なら Unit.status を "OCCUPIED" に
    is_active=False なら Unit.status を "REPAIRING" に更新し、vacant_sinceを設定
    """
    if lease.unit:
        if lease.is_active:
            lease.unit.status = 'OCCUPIED'
            update_fields = ['status']
        else:
            lease.unit.status = 'REPAIRING'
            # vacant_sinceが空なら今日の日付をセット（既に入っている場合は上書きしない）
            if not lease.unit.vacant_since:
                lease.unit.vacant_since = timezone.localdate()  # USE_TZ=Trueの場合、localdate()を使用
                update_fields = ['status', 'vacant_since']
            else:
                update_fields = ['status']
        lease.unit.save(update_fields=update_fields)


@receiver(post_save, sender=Lease)
def handle_lease_save(sender, instance, created, **kwargs):
    """
    Lease保存時の処理
    1. Unitステータス同期
    2. 更新通知タスクの作成/更新/完了処理
    """
    # Unitステータス同期
    sync_unit_status_on_lease(instance)

    # 更新通知タスクの処理
    unique_key = f"lease:{instance.id}:renewal_notice"
    
    if instance.is_active and instance.renewal_notice_deadline:
        # is_active=True かつ renewal_notice_deadline が設定されている場合
        task, task_created = Task.objects.get_or_create(
            unique_key=unique_key,
            defaults={
                'title': f"{instance.unit} - 更新通知期限",
                'description': f"賃貸契約の更新通知期限が近づいています。\n契約者: {instance.tenant_name}",
                'due_date': instance.renewal_notice_deadline,
                'is_completed': False,
            }
        )
        
        if not task_created:
            # 既存のタスクがある場合、due_dateを更新
            task.due_date = instance.renewal_notice_deadline
            task.is_completed = False
            task.save(update_fields=['due_date', 'is_completed'])
    else:
        # is_active=False または renewal_notice_deadline が空の場合
        # 既存の更新Taskを完了にする
        Task.objects.filter(unique_key=unique_key).update(is_completed=True)

