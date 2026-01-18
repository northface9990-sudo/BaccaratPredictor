"""
바카라 예측 프로그램 v3 - 프로그레스 바 & AI분석 버튼
"""

import tkinter as tk
from tkinter import messagebox
from typing import List, Optional
from collections import Counter
import statistics
import random
import threading
import time


class BaccaratPredictor:
    """바카라 예측 알고리즘"""
    
    def __init__(self):
        self.algorithm_reversed = False
        self.history = []
        
    def analyze_human_pattern(self, sequence: List[str]) -> dict:
        """인간의 선택 패턴 분석"""
        analysis = {}
        
        counter = Counter(sequence)
        analysis['frequency'] = dict(counter)
        analysis['frequency_variance'] = self._calculate_frequency_variance(counter)
        analysis['run_patterns'] = self._analyze_runs(sequence)
        analysis['periodicity'] = self._analyze_periodicity(sequence)
        analysis['symmetry_score'] = self._calculate_symmetry(sequence)
        analysis['tie_count'] = sequence.count('T')
        analysis['has_tie'] = 'T' in sequence
        
        return analysis
    
    def _calculate_frequency_variance(self, counter: Counter) -> float:
        if not counter:
            return 0
        frequencies = list(counter.values())
        if len(frequencies) < 2:
            return 0
        return statistics.variance(frequencies)
    
    def _analyze_runs(self, sequence: List[str]) -> dict:
        runs = []
        current_run = 1
        
        for i in range(1, len(sequence)):
            if sequence[i] == sequence[i-1]:
                current_run += 1
            else:
                runs.append(current_run)
                current_run = 1
        runs.append(current_run)
        
        return {
            'max_run_length': max(runs) if runs else 0,
            'avg_run_length': sum(runs) / len(runs) if runs else 0,
            'run_count': len(runs)
        }
    
    def _analyze_periodicity(self, sequence: List[str]) -> dict:
        periodicity = {}
        
        for period in [2, 3, 4]:
            matches = 0
            for i in range(len(sequence) - period):
                if sequence[i] == sequence[i + period]:
                    matches += 1
            periodicity[f'period_{period}'] = matches / (len(sequence) - period) if len(sequence) > period else 0
        
        return periodicity
    
    def _calculate_symmetry(self, sequence: List[str]) -> float:
        if len(sequence) < 2:
            return 0
        
        symmetry_count = 0
        for i in range(len(sequence) // 2):
            if sequence[i] == sequence[-(i+1)]:
                symmetry_count += 1
        
        return symmetry_count / (len(sequence) // 2)
    
    def predict_next_six(self, sequence: List[str]) -> List[str]:
        """12개 입력값 기반 6개 예측"""
        self.history = sequence.copy()
        
        analysis = self.analyze_human_pattern(sequence)
        
        if analysis['has_tie']:
            self.algorithm_reversed = not self.algorithm_reversed
        
        predictions = []
        
        frequency = analysis['frequency']
        p_freq = frequency.get('P', 0)
        b_freq = frequency.get('B', 0)
        
        for i in range(6):
            if p_freq <= b_freq:
                base_prediction = 'P'
            else:
                base_prediction = 'B'
            
            if len(predictions) > 0:
                last_pred = predictions[-1]
                if last_pred == 'P':
                    if self.algorithm_reversed:
                        base_prediction = 'B'
                    else:
                        base_prediction = 'P'
                else:
                    if self.algorithm_reversed:
                        base_prediction = 'P'
                    else:
                        base_prediction = 'B'
            
            if analysis['periodicity']['period_3'] > 0.5:
                if i >= 3:
                    base_prediction = 'B' if predictions[i-3] == 'P' else 'P'
            
            predictions.append(base_prediction)
            
            if base_prediction == 'P':
                p_freq += 1
            else:
                b_freq += 1
        
        return predictions
    
    def get_algorithm_state(self) -> dict:
        return {
            'reversed': self.algorithm_reversed,
            'history_count': len(self.history),
        }


class BaccaratPredictorGUI:
    """세련된 UI의 바카라 예측 프로그램 v3"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("바카라 AI 예측프로그램")
        self.root.geometry("1100x850")
        self.root.resizable(False, False)
        self.root.configure(bg='#f0f0f0')
        
        self.predictor = BaccaratPredictor()
        self.input_sequence = []
        self.predictions = []
        
        # 선택 팝업 관리
        self.selection_popup = None
        self.current_selection_index = None
        
        # 분석 중 플래그
        self.is_analyzing = False
        
        self._create_widgets()
    
    def _create_widgets(self):
        """UI 구성"""
        
        # 제목
        title_frame = tk.Frame(self.root, bg='#f0f0f0')
        title_frame.pack(pady=15)
        
        title_label = tk.Label(
            title_frame,
            text="바카라AI 예측프로그램",
            font=("Arial", 32, "bold"),
            bg='#f0f0f0',
            fg='#1a1a1a'
        )
        title_label.pack()
        
        # 메인 컨테이너
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=25, pady=15)
        
        # 좌측: 입력 그리드
        left_frame = tk.Frame(main_container, bg='#ffffff', relief=tk.SOLID, bd=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 25))
        
        input_label = tk.Label(
            left_frame,
            text="입력",
            font=("Arial", 16, "bold"),
            bg='#ffffff',
            fg='#333333'
        )
        input_label.pack(pady=15)
        
        # 12개 입력 그리드 (6행 2열)
        grid_frame = tk.Frame(left_frame, bg='#ffffff')
        grid_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        self.input_cells = []
        for row in range(6):
            for col in range(2):
                cell = tk.Button(
                    grid_frame,
                    text="",
                    width=12,
                    height=5,
                    font=("Arial", 14, "bold"),
                    bg='#f8f8f8',
                    fg='#333333',
                    relief=tk.SOLID,
                    bd=1,
                    activebackground='#e8e8e8',
                    command=lambda r=row, c=col: self._on_cell_click(r, c)
                )
                cell.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
                self.input_cells.append((row, col, cell))
        
        # 그리드 가중치
        for i in range(6):
            grid_frame.grid_rowconfigure(i, weight=1)
        for i in range(2):
            grid_frame.grid_columnconfigure(i, weight=1)
        
        # 우측: 예측 그리드
        right_frame = tk.Frame(main_container, bg='#ffffff', relief=tk.SOLID, bd=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        result_label = tk.Label(
            right_frame,
            text="예측",
            font=("Arial", 16, "bold"),
            bg='#ffffff',
            fg='#333333'
        )
        result_label.pack(pady=15)
        
        # 6개 예측 그리드 (6행 1열)
        result_grid_frame = tk.Frame(right_frame, bg='#ffffff')
        result_grid_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        self.result_cells = []
        for row in range(6):
            cell = tk.Button(
                result_grid_frame,
                text="",
                width=8,
                height=5,
                font=("Arial", 14, "bold"),
                bg='#f8f8f8',
                fg='#999999',
                relief=tk.SOLID,
                bd=1,
                state=tk.DISABLED
            )
            cell.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
            self.result_cells.append(cell)
        
        # 하단: 상태 표시 및 프로그레스 바
        status_frame = tk.Frame(self.root, bg='#f0f0f0')
        status_frame.pack(fill=tk.X, padx=25, pady=10)
        
        # 상태 텍스트
        status_text_frame = tk.Frame(status_frame, bg='#f0f0f0')
        status_text_frame.pack(fill=tk.X, pady=(0, 8))
        
        self.status_label = tk.Label(
            status_text_frame,
            text="입력 대기 중: 0/12",
            font=("Arial", 11, "bold"),
            bg='#f0f0f0',
            fg='#0066FF'
        )
        self.status_label.pack(side=tk.LEFT)
        
        self.algo_label = tk.Label(
            status_text_frame,
            text="알고리즘: 정상",
            font=("Arial", 11, "bold"),
            bg='#f0f0f0',
            fg='#00CC00'
        )
        self.algo_label.pack(side=tk.RIGHT)
        
        # 프로그레스 바 배경
        progress_bg_frame = tk.Frame(status_frame, bg='#e0e0e0', height=25, relief=tk.SOLID, bd=1)
        progress_bg_frame.pack(fill=tk.X, pady=(0, 10))
        progress_bg_frame.pack_propagate(False)
        
        # 프로그레스 바
        self.progress_bar = tk.Frame(progress_bg_frame, bg='#0066FF', height=25)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.Y)
        self.progress_bar.pack_propagate(False)
        
        # 프로그레스 텍스트
        self.progress_text = tk.Label(
            progress_bg_frame,
            text="0%",
            font=("Arial", 10, "bold"),
            bg='#e0e0e0',
            fg='#333333'
        )
        self.progress_text.pack(side=tk.LEFT, padx=10)
        
        # 하단: 버튼
        button_frame = tk.Frame(self.root, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=25, pady=15)
        
        # 좌측 버튼 그룹
        left_button_group = tk.Frame(button_frame, bg='#f0f0f0')
        left_button_group.pack(side=tk.LEFT)
        
        # 입력 선택 버튼들
        input_buttons_frame = tk.Frame(left_button_group, bg='#f0f0f0')
        input_buttons_frame.pack(side=tk.LEFT, padx=(0, 15))
        
        # P 버튼
        p_btn = tk.Button(
            input_buttons_frame,
            text="P",
            width=4,
            height=2,
            font=("Arial", 14, "bold"),
            bg='#0066FF',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#0052CC',
            command=lambda: self._quick_select('P')
        )
        p_btn.pack(side=tk.LEFT, padx=4)
        
        # B 버튼
        b_btn = tk.Button(
            input_buttons_frame,
            text="B",
            width=4,
            height=2,
            font=("Arial", 14, "bold"),
            bg='#FF0000',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#CC0000',
            command=lambda: self._quick_select('B')
        )
        b_btn.pack(side=tk.LEFT, padx=4)
        
        # T 버튼
        t_btn = tk.Button(
            input_buttons_frame,
            text="T",
            width=4,
            height=2,
            font=("Arial", 14, "bold"),
            bg='#00CC00',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#009900',
            command=lambda: self._quick_select('T')
        )
        t_btn.pack(side=tk.LEFT, padx=4)
        
        # 취소 버튼
        cancel_btn = tk.Button(
            input_buttons_frame,
            text="취소",
            width=4,
            height=2,
            font=("Arial", 11, "bold"),
            bg='#999999',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#777777',
            command=self._cancel_selection
        )
        cancel_btn.pack(side=tk.LEFT, padx=4)
        
        # 우측 버튼 그룹
        right_button_group = tk.Frame(button_frame, bg='#f0f0f0')
        right_button_group.pack(side=tk.RIGHT)
        
        # AI분석 버튼
        self.analyze_btn = tk.Button(
            right_button_group,
            text="AI분석",
            width=10,
            height=2,
            font=("Arial", 12, "bold"),
            bg='#1a1a1a',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#333333',
            command=self._start_analysis
        )
        self.analyze_btn.pack(side=tk.LEFT, padx=4)
        
        # 리셋 버튼
        self.reset_btn = tk.Button(
            right_button_group,
            text="리셋",
            width=10,
            height=2,
            font=("Arial", 12, "bold"),
            bg='#666666',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#555555',
            command=self._reset
        )
        self.reset_btn.pack(side=tk.LEFT, padx=4)
    
    def _on_cell_click(self, row: int, col: int):
        """셀 클릭 시 선택 팝업 표시"""
        index = row * 2 + col
        
        if index < len(self.input_sequence):
            messagebox.showwarning("경고", f"이미 입력된 셀입니다.")
            return
        
        if index != len(self.input_sequence):
            messagebox.showwarning("경고", f"순서대로 입력해주세요. 현재: #{len(self.input_sequence)+1}")
            return
        
        self.current_selection_index = index
        
        # 셀의 위치 계산
        cell_widget = None
        for r, c, w in self.input_cells:
            if r == row and c == col:
                cell_widget = w
                break
        
        if cell_widget:
            x = cell_widget.winfo_rootx() + cell_widget.winfo_width() // 2
            y = cell_widget.winfo_rooty() + cell_widget.winfo_height() // 2
            
            self._show_selection_popup(x, y)
    
    def _show_selection_popup(self, x: int, y: int):
        """선택 팝업 표시"""
        if self.selection_popup:
            self.selection_popup.destroy()
        
        self.selection_popup = tk.Toplevel(self.root)
        self.selection_popup.geometry("200x180")
        self.selection_popup.resizable(False, False)
        self.selection_popup.configure(bg='#ffffff')
        self.selection_popup.wm_overrideredirect(True)
        self.selection_popup.geometry(f"+{x-100}+{y-90}")
        
        # 팝업 배경
        popup_frame = tk.Frame(self.selection_popup, bg='#ffffff', relief=tk.SOLID, bd=1)
        popup_frame.pack(fill=tk.BOTH, expand=True)
        
        # P 버튼
        p_btn = tk.Button(
            popup_frame,
            text="P",
            width=8,
            height=2,
            font=("Arial", 14, "bold"),
            bg='#0066FF',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#0052CC',
            command=lambda: self._select_value('P')
        )
        p_btn.pack(padx=8, pady=5, fill=tk.BOTH, expand=True)
        
        # B 버튼
        b_btn = tk.Button(
            popup_frame,
            text="B",
            width=8,
            height=2,
            font=("Arial", 14, "bold"),
            bg='#FF0000',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#CC0000',
            command=lambda: self._select_value('B')
        )
        b_btn.pack(padx=8, pady=5, fill=tk.BOTH, expand=True)
        
        # T 버튼
        t_btn = tk.Button(
            popup_frame,
            text="T",
            width=8,
            height=2,
            font=("Arial", 14, "bold"),
            bg='#00CC00',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#009900',
            command=lambda: self._select_value('T')
        )
        t_btn.pack(padx=8, pady=5, fill=tk.BOTH, expand=True)
        
        # 취소 버튼
        cancel_btn = tk.Button(
            popup_frame,
            text="취소",
            width=8,
            height=1,
            font=("Arial", 10, "bold"),
            bg='#999999',
            fg='#ffffff',
            relief=tk.SOLID,
            bd=1,
            activebackground='#777777',
            command=self._cancel_selection
        )
        cancel_btn.pack(padx=8, pady=5, fill=tk.BOTH, expand=True)
    
    def _select_value(self, value: str):
        """값 선택"""
        if self.current_selection_index is None:
            return
        
        self.input_sequence.append(value)
        
        # 셀 업데이트
        row = self.current_selection_index // 2
        col = self.current_selection_index % 2
        
        color_map = {'P': '#0066FF', 'B': '#FF0000', 'T': '#00CC00'}
        for r, c, cell in self.input_cells:
            if r == row and c == col:
                cell.config(text=value, bg=color_map[value], fg='#ffffff')
                break
        
        self._update_status()
        
        if self.selection_popup:
            self.selection_popup.destroy()
            self.selection_popup = None
        
        self.current_selection_index = None
    
    def _quick_select(self, value: str):
        """하단 버튼으로 빠른 선택"""
        if self.current_selection_index is not None:
            self._select_value(value)
    
    def _cancel_selection(self):
        """선택 취소"""
        if self.selection_popup:
            self.selection_popup.destroy()
            self.selection_popup = None
        self.current_selection_index = None
    
    def _update_status(self):
        """상태 업데이트"""
        count = len(self.input_sequence)
        self.status_label.config(text=f"입력 대기 중: {count}/12")
    
    def _start_analysis(self):
        """분석 시작"""
        if len(self.input_sequence) != 12:
            messagebox.showwarning("경고", "12개의 입력값을 모두 입력해주세요.")
            return
        
        if self.is_analyzing:
            return
        
        self.is_analyzing = True
        self.analyze_btn.config(state=tk.DISABLED)
        self.reset_btn.config(state=tk.DISABLED)
        
        # 스레드에서 분석 실행
        analysis_thread = threading.Thread(target=self._analysis_thread)
        analysis_thread.daemon = True
        analysis_thread.start()
    
    def _analysis_thread(self):
        """분석 스레드"""
        try:
            # 6~12초 사이의 랜덤 시간
            total_time = random.uniform(6, 12)
            steps = 100
            step_time = total_time / steps
            
            # 프로그레스 바 업데이트
            for i in range(1, steps + 1):
                progress = int((i / steps) * 100)
                
                # UI 업데이트
                self.root.after(0, self._update_progress, progress)
                
                time.sleep(step_time)
            
            # 예측 실행
            self.predictions = self.predictor.predict_next_six(self.input_sequence)
            
            # 결과 표시
            self.root.after(0, self._show_results)
            
        finally:
            self.is_analyzing = False
            self.root.after(0, self._enable_buttons)
    
    def _update_progress(self, progress: int):
        """프로그레스 바 업데이트"""
        # 프로그레스 바 너비 계산
        total_width = 1050  # 전체 프레임 너비 (대략)
        progress_width = int((total_width * progress) / 100)
        
        self.progress_bar.config(width=progress_width)
        self.progress_text.config(text=f"{progress}%")
        self.root.update_idletasks()
    
    def _show_results(self):
        """결과 표시"""
        color_map = {'P': '#0066FF', 'B': '#FF0000', 'T': '#00CC00'}
        for i, pred in enumerate(self.predictions):
            self.result_cells[i].config(
                text=pred,
                bg=color_map[pred],
                fg='#ffffff',
                state=tk.NORMAL
            )
        
        algo_state = self.predictor.get_algorithm_state()
        status_text = "반전" if algo_state['reversed'] else "정상"
        self.algo_label.config(text=f"알고리즘: {status_text}")
        
        messagebox.showinfo("성공", "AI 분석이 완료되었습니다!")
    
    def _enable_buttons(self):
        """버튼 활성화"""
        self.analyze_btn.config(state=tk.NORMAL)
        self.reset_btn.config(state=tk.NORMAL)
    
    def _reset(self):
        """초기화"""
        if self.is_analyzing:
            messagebox.showwarning("경고", "분석 중에는 리셋할 수 없습니다.")
            return
        
        self.input_sequence = []
        self.predictions = []
        self.predictor = BaccaratPredictor()
        
        # 입력 셀 초기화
        for r, c, cell in self.input_cells:
            cell.config(text="", bg='#f8f8f8', fg='#333333')
        
        # 결과 셀 초기화
        for cell in self.result_cells:
            cell.config(text="", bg='#f8f8f8', fg='#999999', state=tk.DISABLED)
        
        # 프로그레스 바 초기화
        self.progress_bar.config(width=0)
        self.progress_text.config(text="0%")
        
        self.status_label.config(text="입력 대기 중: 0/12")
        self.algo_label.config(text="알고리즘: 정상")
        
        if self.selection_popup:
            self.selection_popup.destroy()
            self.selection_popup = None
        self.current_selection_index = None


def main():
    root = tk.Tk()
    app = BaccaratPredictorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
