import threading
import tkinter as tk
from dataclasses import dataclass

import pyautogui

from anyview_toolkit.copy_question import copy_question
from anyview_toolkit.type_answer import type_answer


@dataclass(frozen=True)
class Config:
    countdown_time = 3  # 倒计时秒数
    reset_time = 3  # 重置秒数

    button_width = 20  # 按钮宽度
    copy_question_button_text = "复制题目"
    type_answer_button_text = "输入答案"

    info_color = "blue"
    warning_color = "orange"
    success_color = "green"


class AnyviewToolkitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Anyview Toolkit")
        self.root.geometry("480x360")

        self.cancel_after_id = None
        self.is_counting = False

        self._idle_after_id = None

        self.copy_button = tk.Button(
            root,
            text="复制题目",
            width=Config.button_width,
            command=lambda: self.start_countdown(
                self.copy_button,
                Config.countdown_time,
                copy_question,
                Config.copy_question_button_text,
            ),
        )
        self.copy_button.pack(padx=15, pady=10)

        self.type_button = tk.Button(
            root,
            text="输入答案",
            width=Config.button_width,
            command=lambda: self.start_countdown(
                self.type_button,
                Config.countdown_time,
                type_answer,
                Config.type_answer_button_text,
            ),
        )
        self.type_button.pack(padx=15, pady=10)

        self.stop_button = tk.Button(
            root,
            text="停止倒计时",
            width=Config.button_width,
            fg="red",
            command=self.stop_countdown,
        )
        self.stop_button.pack(padx=15, pady=10)

        # 状态提示标签
        self.status_label = tk.Label(root, text="状态：空闲", fg=Config.info_color)
        self.status_label.pack(pady=10)

    def start_countdown(self, btn, remaining: int, task_func, task_name: str):
        # 禁用所有功能按钮，防止重复点击或交叉触发
        self.copy_button.config(state=tk.DISABLED)
        self.type_button.config(state=tk.DISABLED)
        self.is_counting = True

        if remaining > 0 and self.is_counting:
            self.status_label.config(
                text=f"⏱ {remaining} 秒后 {task_name}", fg=Config.info_color
            )
            self.cancel_after_id = self.root.after(
                1000,
                lambda: self.start_countdown(btn, remaining - 1, task_func, task_name),
            )
        elif self.is_counting:
            self.is_counting = False
            self.cancel_after_id = None
            btn.config(text="执行中...")
            self.status_label.config(
                text=f"状态：正在执行 {task_name}...", fg=Config.info_color
            )
            threading.Thread(
                target=self.run_task, args=(btn, task_func), daemon=True
            ).start()

    def reset_button(self, btn, msg: str | None = None):
        # 恢复所有功能按钮
        self.copy_button.config(state=tk.NORMAL)
        self.type_button.config(state=tk.NORMAL)

        btn.config(
            text=Config.copy_question_button_text
            if btn == self.copy_button
            else Config.type_answer_button_text
        )

        if msg:
            self.status_label.config(text=msg, fg=Config.warning_color)
        else:
            self.status_label.config(text="✅执行完毕！", fg=Config.success_color)

        self.set_idle_status(Config.reset_time)

    def stop_countdown(self):
        if self.cancel_after_id is not None:
            self.root.after_cancel(self.cancel_after_id)
            self.cancel_after_id = None

        if self.is_counting:
            self.is_counting = False
            self.copy_button.config(state=tk.NORMAL)
            self.type_button.config(state=tk.NORMAL)
            self.status_label.config(text="❌倒计时已取消", fg=Config.warning_color)
            self.set_idle_status(Config.reset_time)

    def run_task(self, btn, task_func):
        try:
            task_func()
            self.root.after(0, lambda: self.reset_button(btn))
        except pyautogui.FailSafeException:
            self.root.after(
                0,
                lambda: self.reset_button(btn, "⚠️已触发安全中断（鼠标移至屏幕角落）"),
            )

    def set_idle_status(self, reset_time):
        """自动还原为“状态：空闲”"""
        if hasattr(self, "_idle_after_id") and self._idle_after_id is not None:
            self.root.after_cancel(self._idle_after_id)

        self._idle_after_id = self.root.after(
            reset_time * 1000,
            lambda: self.status_label.config(text="状态：空闲", fg=Config.info_color),
        )


def main():
    root = tk.Tk()
    app = AnyviewToolkitApp(root)  # noqa: F841
    root.mainloop()


if __name__ == "__main__":
    main()
