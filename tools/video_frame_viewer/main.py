import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
from PIL import Image, ImageTk
import os

class VideoFrameViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Frame Viewer for Dataset Creation")
        
        # Variables
        self.video_path = ""
        self.video_name = ""
        self.cap = None
        self.total_frames = 0
        self.current_frame_idx = 0
        self.fps = 0.0
        self.resolution = ""
        self.current_image = None
        self._is_updating_slider = False
        
        self.setup_ui()
        self.setup_bindings()
        
    def setup_ui(self):
        # Top frame - Controls
        top_frame = tk.Frame(self.root)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        self.btn_open = tk.Button(top_frame, text="Open Video", command=self.open_video)
        self.btn_open.pack(side=tk.LEFT, padx=5)
        
        # Info Frame
        info_frame = tk.Frame(self.root)
        info_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        tk.Label(info_frame, text="Video:").grid(row=0, column=0, sticky="w")
        self.lbl_video_path = tk.Entry(info_frame, width=80, state='readonly')
        self.lbl_video_path.grid(row=0, column=1, padx=5)
        
        self.btn_copy_path = tk.Button(info_frame, text="Copy Path", command=self.copy_path)
        self.btn_copy_path.grid(row=0, column=2, padx=5)
        self.btn_copy_name = tk.Button(info_frame, text="Copy Name", command=self.copy_name)
        self.btn_copy_name.grid(row=0, column=3, padx=5)
        
        tk.Label(info_frame, text="Frame:").grid(row=1, column=0, sticky="w")
        self.lbl_frame_info = tk.Label(info_frame, text="0 / 0", font=("Arial", 12, "bold"))
        self.lbl_frame_info.grid(row=1, column=1, sticky="w", padx=5)
        
        self.btn_copy_frame = tk.Button(info_frame, text="Copy Frame ID", command=self.copy_frame)
        self.btn_copy_frame.grid(row=1, column=2, padx=5)
        
        self.btn_copy_all = tk.Button(info_frame, text="Copy Name + Frame (C)", command=self.copy_all)
        self.btn_copy_all.grid(row=1, column=3, padx=5)
        
        # Image display
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(side=tk.TOP, padx=5, pady=5, expand=True, fill=tk.BOTH)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="black")
        self.canvas.pack(expand=True, fill=tk.BOTH)
        self.canvas.bind('<Configure>', self.on_resize)
        
        # Slider frame
        slider_frame = tk.Frame(self.root)
        slider_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=0)
        
        self.slider = tk.Scale(slider_frame, from_=0, to=100, orient=tk.HORIZONTAL, command=self.on_slider_move, showvalue=0)
        self.slider.pack(fill=tk.X, expand=True, padx=5)
        
        self.lbl_video_stats = tk.Label(slider_frame, text="FPS: -- | Resolution: --", fg="gray")
        self.lbl_video_stats.pack(side=tk.BOTTOM, pady=2)
        
        # Bottom frame - Navigation
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
        
        self.btn_prev = tk.Button(bottom_frame, text="< Prev Frame (Left)", command=self.prev_frame)
        self.btn_prev.pack(side=tk.LEFT, padx=5)
        
        self.btn_next = tk.Button(bottom_frame, text="Next Frame > (Right)", command=self.next_frame)
        self.btn_next.pack(side=tk.LEFT, padx=5)
        
        tk.Label(bottom_frame, text="Jump to:").pack(side=tk.LEFT, padx=5)
        self.entry_jump = tk.Entry(bottom_frame, width=10)
        self.entry_jump.pack(side=tk.LEFT, padx=5)
        self.entry_jump.bind('<Return>', self.jump_to_frame)
        self.btn_jump = tk.Button(bottom_frame, text="Go", command=self.jump_to_frame)
        self.btn_jump.pack(side=tk.LEFT, padx=5)
        
    def setup_bindings(self):
        self.root.bind('<Left>', lambda e: self.prev_frame())
        self.root.bind('<Right>', lambda e: self.next_frame())
        self.root.bind('c', lambda e: self.copy_all())
        
    def open_video(self):
        file_path = filedialog.askopenfilename(
            title="Select Video",
            filetypes=[("Video files", "*.mp4 *.avi *.mkv *.mov *.wmv"), ("All files", "*.*")]
        )
        if file_path:
            self.load_video(file_path)
            
    def load_video(self, path):
        if self.cap is not None:
            self.cap.release()
            
        self.video_path = path
        self.video_name = os.path.basename(path)
        self.cap = cv2.VideoCapture(path)
        
        if not self.cap.isOpened():
            messagebox.showerror("Error", f"Could not open video {path}")
            return
            
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.resolution = f"{width}x{height}"
        self.current_frame_idx = 0
        
        self.lbl_video_stats.config(text=f"FPS: {self.fps:.2f} | Resolution: {self.resolution}")
        self.slider.config(to=max(0, self.total_frames - 1))
        
        self.lbl_video_path.config(state='normal')
        self.lbl_video_path.delete(0, tk.END)
        self.lbl_video_path.insert(0, self.video_path)
        self.lbl_video_path.config(state='readonly')
        
        self.show_frame()
        
    def show_frame(self):
        if self.cap is None:
            return
            
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.current_frame_idx)
        ret, frame = self.cap.read()
        
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame)
            
            # Resize for display
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width > 10 and canvas_height > 10:
                img_ratio = image.width / image.height
                canvas_ratio = canvas_width / canvas_height
                
                if img_ratio > canvas_ratio:
                    new_width = canvas_width
                    new_height = int(canvas_width / img_ratio)
                else:
                    new_height = canvas_height
                    new_width = int(canvas_height * img_ratio)
                    
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
            self.current_image = ImageTk.PhotoImage(image)
            self.canvas.delete("all")
            self.canvas.create_image(
                canvas_width//2, canvas_height//2,
                image=self.current_image, anchor=tk.CENTER
            )
            
        self.lbl_frame_info.config(text=f"{self.current_frame_idx} / {max(0, self.total_frames - 1)}")
        
        self._is_updating_slider = True
        self.slider.set(self.current_frame_idx)
        self._is_updating_slider = False
        
    def prev_frame(self):
        if self.cap is not None and self.current_frame_idx > 0:
            self.current_frame_idx -= 1
            self.show_frame()
            
    def next_frame(self):
        if self.cap is not None and self.current_frame_idx < self.total_frames - 1:
            self.current_frame_idx += 1
            self.show_frame()
            
    def jump_to_frame(self, event=None):
        if self.cap is None:
            return
        try:
            target = int(self.entry_jump.get())
            if 0 <= target < self.total_frames:
                self.current_frame_idx = target
                self.show_frame()
            else:
                messagebox.showwarning("Warning", f"Frame must be between 0 and {self.total_frames-1}")
        except ValueError:
            messagebox.showwarning("Warning", "Please enter a valid frame number")

    def on_slider_move(self, val):
        if self._is_updating_slider or self.cap is None:
            return
        self.current_frame_idx = int(val)
        self.show_frame()

    def copy_to_clipboard(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        
    def copy_path(self):
        self.copy_to_clipboard(self.video_path)
        
    def copy_name(self):
        self.copy_to_clipboard(self.video_name)
        
    def copy_frame(self):
        self.copy_to_clipboard(str(self.current_frame_idx))
        
    def copy_all(self):
        text = f"{self.video_name}\t{self.current_frame_idx}"
        self.copy_to_clipboard(text)
        
    def on_resize(self, event):
        if not hasattr(self, '_last_width'):
            self._last_width = event.width
            self._last_height = event.height
            return
            
        if self._last_width == event.width and self._last_height == event.height:
            return
            
        self._last_width = event.width
        self._last_height = event.height
        
        if self.cap is not None:
            if hasattr(self, '_resize_job') and self._resize_job:
                self.root.after_cancel(self._resize_job)
            self._resize_job = self.root.after(100, self.show_frame)

if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("1000x700")
    app = VideoFrameViewer(root)
    root.mainloop()
