from datetime import datetime, timedelta
from typing import Dict, List, Any

ACHIEVEMENT_DEFS = {
    "first_tomato": {"name": "初次尝试", "desc": "完成第一个番茄"},
    "five_in_a_day": {"name": "高产一天", "desc": "一天内完成 5 个番茄"},
    "ten_total": {"name": "渐入佳境", "desc": "累计完成 10 个番茄"},
    "marathon": {"name": "专注大师", "desc": "累计专注超过 10 小时"},
    "streak_3": {"name": "持之以恒", "desc": "连续 3 天每天都有番茄完成"}
}

class AchievementService:
    def check_achievements(self, sessions: List[Dict], existing: Dict[str, Any]) -> Dict[str, Any]:
        new_unlocks = {}
        
        completed = [s for s in sessions if s.get("completed") and s.get("type") == "focus"]
        
        if len(completed) >= 1 and "first_tomato" not in existing:
            new_unlocks["first_tomato"] = {"unlocked_at": datetime.now().isoformat()}
        
        if len(completed) >= 10 and "ten_total" not in existing:
            new_unlocks["ten_total"] = {"unlocked_at": datetime.now().isoformat()}
        
        total_minutes = sum(s.get("duration_minutes", 25) for s in completed)
        if total_minutes >= 600 and "marathon" not in existing:
            new_unlocks["marathon"] = {"unlocked_at": datetime.now().isoformat()}
        
        if self._has_five_in_a_day(completed) and "five_in_a_day" not in existing:
            new_unlocks["five_in_a_day"] = {"unlocked_at": datetime.now().isoformat()}
        
        if self._has_streak_3(completed) and "streak_3" not in existing:
            new_unlocks["streak_3"] = {"unlocked_at": datetime.now().isoformat()}
        
        return new_unlocks

    def _has_five_in_a_day(self, sessions: List[Dict]) -> bool:
        from collections import Counter
        dates = []
        for s in sessions:
            try:
                dt = datetime.fromisoformat(s.get("completed_at", ""))
                dates.append(dt.date().isoformat())
            except (ValueError, TypeError):
                pass
        counts = Counter(dates)
        return any(c >= 5 for c in counts.values())

    def _has_streak_3(self, sessions: List[Dict]) -> bool:
        dates = set()
        for s in sessions:
            try:
                dt = datetime.fromisoformat(s.get("completed_at", ""))
                dates.add(dt.date())
            except (ValueError, TypeError):
                pass
        if not dates:
            return False
        sorted_dates = sorted(dates)
        streak = 1
        for i in range(1, len(sorted_dates)):
            if sorted_dates[i] - sorted_dates[i-1] == timedelta(days=1):
                streak += 1
                if streak >= 3:
                    return True
            else:
                streak = 1
        return False

    def get_all_achievements(self) -> Dict[str, Dict[str, str]]:
        return {k: v.copy() for k, v in ACHIEVEMENT_DEFS.items()}
