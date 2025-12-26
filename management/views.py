from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Q
from .models import Task, IncomeExpense, Unit, Lease


def dashboard_view(request):
    """
    ダッシュボードビュー
    - 本日〜7日以内に期限が来る未完了タスク（期限順）
    - 今月の収支（収入合計・支出合計・差引）
    """
    today = timezone.localdate()  # USE_TZ=Trueの場合、localdate()を使用
    today_plus_7 = today + timedelta(days=7)
    today_plus_2 = today + timedelta(days=2)

    # 本日〜7日以内に期限が来る未完了タスク（期限順）
    tasks = Task.objects.filter(
        is_completed=False,
        due_date__gte=today,
        due_date__lte=today_plus_7
    ).order_by('due_date')

    # 今月の収支
    current_month_start = today.replace(day=1)
    current_month_end = (current_month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)

    income_expenses = IncomeExpense.objects.filter(
        date__gte=current_month_start,
        date__lte=current_month_end
    )

    income = income_expenses.filter(entry_type='INCOME').aggregate(
        total=Sum('amount')
    )['total'] or 0

    expense = income_expenses.filter(entry_type='EXPENSE').aggregate(
        total=Sum('amount')
    )['total'] or 0

    net = income - expense

    # 空室一覧（VACANTまたはREPAIRING）
    vacant_units = Unit.objects.filter(
        status__in=['VACANT', 'REPAIRING']
    ).select_related('property').order_by('vacant_since', 'property__name', 'unit_number')
    
    # 放置日数と次にやることを計算してリストに追加
    vacant_units_with_days = []
    for unit in vacant_units:
        days_vacant = None
        if unit.vacant_since:
            days_vacant = (today - unit.vacant_since).days
        
        vacant_units_with_days.append({
            'unit': unit,
            'days_vacant': days_vacant,
            'next_action': get_next_action(unit),
        })

    context = {
        'tasks': tasks,
        'income': f"{income:,}",
        'expense': f"{expense:,}",
        'net': f"{net:,}",
        'today': today,
        'today_plus_2': today_plus_2,
        'vacant_units': vacant_units_with_days,
    }

    return render(request, 'dashboard.html', context)


def get_next_action(unit):
    """
    空室Unitの次にやることを返す（Task連動版・堅牢版）
    そのUnitに紐づく最も期限が近い未完了Taskを取得
    """
    today = timezone.localdate()

    # 1) Lease経由（正攻法：DB側で絞り込み）
    lease_ids = list(Lease.objects.filter(unit=unit).values_list('id', flat=True))
    q = Q()
    for lease_id in lease_ids:
        # unique_key = "lease:{id}:renewal_notice" の形式
        # 将来の拡張に備えて prefix一致でも対応可能
        q |= Q(unique_key=f"lease:{lease_id}:renewal_notice")
        # もし他の形式も混ざる場合は以下も追加
        # q |= Q(unique_key__startswith=f"lease:{lease_id}:")

    lease_task = None
    if q:
        lease_task = Task.objects.filter(
            is_completed=False,
        ).filter(q).exclude(due_date__isnull=True).order_by('due_date').first()

    # 2) titleマッチ（フォールバック：誤爆し得るので優先度低）
    # Unit.__str__ が「物件名 - 部屋番号」の安定表現なので、比較的安全だが注意
    title_task = Task.objects.filter(
        is_completed=False,
        title__icontains=str(unit),
    ).exclude(due_date__isnull=True).order_by('due_date').first()

    # 3) 近い方を選ぶ（Lease経由を優先）
    candidates = [t for t in [lease_task, title_task] if t]
    if candidates:
        nearest = min(candidates, key=lambda t: t.due_date)
        days_until = (nearest.due_date - today).days
        if days_until < 0:
            return f"【期限切れ】{nearest.title}"
        elif days_until <= 7:
            return f"【期限間近】{nearest.title}"
        return nearest.title

    # 4) Taskがないなら固定文
    if unit.status == "REPAIRING":
        return "業者手配 / 完了確認"
    if unit.status == "VACANT":
        return "募集条件入力 / 図面アップ"
    return ""


@login_required
@require_POST
def mark_unit_vacant(request, unit_id):
    """
    修繕完了 → 募集開始ボタン
    Unit.status を VACANT に変更
    vacant_since はそのまま（または募集開始日に更新する運用でもOK）
    """
    unit = get_object_or_404(Unit, id=unit_id)
    
    if unit.status == 'REPAIRING':
        unit.status = 'VACANT'
        # vacant_sinceが空の場合は今日の日付をセット（念のため）
        if not unit.vacant_since:
            unit.vacant_since = timezone.localdate()
        unit.save(update_fields=['status', 'vacant_since'])
        messages.success(request, f'{unit.property.name} - {unit.unit_number} を募集開始に変更しました。')
    else:
        messages.warning(request, '修繕中の部屋のみ募集開始に変更できます。')
    
    return redirect('management:dashboard')

