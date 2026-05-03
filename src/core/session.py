class SessionManager:
    """番茄钟会话管理器。
    
    管理番茄周期（专注→短休息→专注→...→长休息→专注）的切换逻辑。
    """
    def __init__(self, cycles_before_long_break: int = 4):
        """初始化会话管理器。
        
        Args:
            cycles_before_long_break: 长休息前的专注次数，默认4次
        """
        self._cycles_before_long_break = cycles_before_long_break
        self._cycle_count = 0
        self._phase = "focus"

    @property
    def current_phase(self) -> str:
        """获取当前阶段（focus/short_break/long_break）。"""
        return self._phase

    @property
    def cycle_count(self) -> int:
        """获取当前已完成的专注周期数。"""
        return self._cycle_count

    @property
    def total_cycles(self) -> int:
        """获取长休息前需要完成的总周期数。"""
        return self._cycles_before_long_break

    def complete_phase(self):
        """完成当前阶段，切换到下一阶段。"""
        if self._phase == "focus":
            self._cycle_count += 1
            if self._cycle_count >= self._cycles_before_long_break:
                self._phase = "long_break"
            else:
                self._phase = "short_break"
        elif self._phase == "short_break":
            self._phase = "focus"
        elif self._phase == "long_break":
            self._cycle_count = 0
            self._phase = "focus"

    def skip_phase(self):
        """跳过当前阶段，直接切换到下一阶段。"""
        self.complete_phase()

    def reset(self):
        """重置会话到初始状态。"""
        self._cycle_count = 0
        self._phase = "focus"

    def get_phase_duration(self, settings: dict) -> int:
        """从设置中获取当前阶段的时长。
        
        Args:
            settings: 配置字典
            
        Returns:
            当前阶段的分钟数
        """
        durations = {
            "focus": settings.get("focus_duration", 25),
            "short_break": settings.get("short_break_duration", 5),
            "long_break": settings.get("long_break_duration", 15)
        }
        return durations.get(self._phase, 25)