import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path


class BatchRenameTool:
    def __init__(self, root):
        self.root = root
        self.root.title("文件批量命名工具")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        self.selected_dir = tk.StringVar()
        self.file_types = tk.StringVar(value="*")
        self.recursive = tk.BooleanVar(value=False)
        self.rename_mode = tk.StringVar(value="prefix")
        self.prefix = tk.StringVar()
        self.digits = tk.IntVar(value=3)
        self.replace_char = tk.StringVar(value="-")
        
        self.create_widgets()
    
    def create_widgets(self):
        # 文件夹选择区域
        frame_dir = ttk.LabelFrame(self.root, text="文件夹选择", padding=10)
        frame_dir.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Entry(frame_dir, textvariable=self.selected_dir, width=50).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_dir, text="选择文件夹", command=self.select_folder).pack(side=tk.LEFT, padx=5)
        
        # 选项区域
        frame_options = ttk.LabelFrame(self.root, text="选项设置", padding=10)
        frame_options.pack(fill=tk.X, padx=10, pady=5)
        
        # 文件类型过滤
        ttk.Label(frame_options, text="文件类型:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(frame_options, textvariable=self.file_types, width=15).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(frame_options, text="(多个类型用逗号分隔，如: jpg,png)").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        # 递归选项
        ttk.Label(frame_options, text="递归处理:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Radiobutton(frame_options, text="仅根目录", variable=self.recursive, value=False).grid(row=1, column=1, padx=5, pady=5)
        ttk.Radiobutton(frame_options, text="包含子文件夹", variable=self.recursive, value=True).grid(row=1, column=2, padx=5, pady=5)
        
        # 重命名模式选择
        frame_mode = ttk.LabelFrame(self.root, text="重命名模式", padding=10)
        frame_mode.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Radiobutton(frame_mode, text="前缀+递增计数", variable=self.rename_mode, value="prefix", command=self.toggle_mode).pack(anchor=tk.W, padx=5)
        ttk.Radiobutton(frame_mode, text="特殊字符替换", variable=self.rename_mode, value="replace", command=self.toggle_mode).pack(anchor=tk.W, padx=5)
        
        # 前缀+递增计数设置
        self.frame_prefix = ttk.LabelFrame(self.root, text="前缀+递增计数设置", padding=10)
        self.frame_prefix.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(self.frame_prefix, text="前缀:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(self.frame_prefix, textvariable=self.prefix, width=20).grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(self.frame_prefix, text="计数位数:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Spinbox(self.frame_prefix, from_=1, to=10, textvariable=self.digits, width=5).grid(row=0, column=3, padx=5, pady=5)
        
        # 特殊字符替换设置
        self.frame_replace = ttk.LabelFrame(self.root, text="特殊字符替换设置", padding=10)
        self.frame_replace.pack(fill=tk.X, padx=10, pady=5)
        self.frame_replace.pack_forget()
        
        ttk.Label(self.frame_replace, text="替换字符:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(self.frame_replace, textvariable=self.replace_char, width=10).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(self.frame_replace, text="(将 - . _ 空格 替换为此字符)").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        
        # 操作按钮
        frame_buttons = ttk.Frame(self.root, padding=10)
        frame_buttons.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(frame_buttons, text="预览重命名", command=self.preview_rename).pack(side=tk.LEFT, padx=10)
        ttk.Button(frame_buttons, text="执行重命名", command=self.execute_rename).pack(side=tk.LEFT, padx=10)
    
    def toggle_mode(self):
        if self.rename_mode.get() == "prefix":
            self.frame_prefix.pack(fill=tk.X, padx=10, pady=5)
            self.frame_replace.pack_forget()
        else:
            self.frame_replace.pack(fill=tk.X, padx=10, pady=5)
            self.frame_prefix.pack_forget()
    
    def select_folder(self):
        folder = filedialog.askdirectory(title="选择文件夹")
        if folder:
            self.selected_dir.set(folder)
    
    def get_files_to_rename(self):
        if not self.selected_dir.get():
            messagebox.showwarning("警告", "请先选择文件夹")
            return []
        
        root_path = Path(self.selected_dir.get())
        if not root_path.exists():
            messagebox.showerror("错误", "文件夹不存在")
            return []
        
        # 获取文件类型列表
        types_str = self.file_types.get().strip()
        if types_str == "*" or not types_str:
            file_types = ["*"]
        else:
            file_types = [t.strip().lower() for t in types_str.split(",")]
        
        files = []
        
        if self.recursive.get():
            # 递归处理所有子文件夹
            for root, dirs, filenames in os.walk(root_path):
                for filename in filenames:
                    file_path = Path(root) / filename
                    if self.matches_file_type(file_path, file_types):
                        files.append(file_path)
        else:
            # 仅处理根目录
            for item in root_path.iterdir():
                if item.is_file() and self.matches_file_type(item, file_types):
                    files.append(item)
        
        return files
    
    def matches_file_type(self, file_path, file_types):
        if "*" in file_types:
            return True
        
        file_ext = file_path.suffix.lower().lstrip(".")
        return file_ext in file_types
    
    def preview_rename(self):
        files = self.get_files_to_rename()
        if not files:
            messagebox.showinfo("信息", "没有找到符合条件的文件")
            return
        
        # 生成新文件名
        rename_list = self.generate_rename_list(files)
        
        # 创建预览窗口
        preview_window = tk.Toplevel(self.root)
        preview_window.title("重命名预览")
        preview_window.geometry("700x400")
        
        # 创建列表框
        frame = ttk.Frame(preview_window, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"共找到 {len(files)} 个文件，以下是重命名预览:").pack(anchor=tk.W)
        
        # 创建滚动条和列表框
        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, width=90, height=15)
        listbox.pack(fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=listbox.yview)
        
        # 填充列表
        for old_name, new_name in rename_list:
            listbox.insert(tk.END, f"{old_name} -> {new_name}")
        
        ttk.Button(frame, text="关闭", command=preview_window.destroy).pack(pady=10)
    
    def generate_rename_list(self, files):
        rename_list = []
        
        if self.rename_mode.get() == "prefix":
            # 前缀+递增计数模式
            prefix = self.prefix.get()
            digits = self.digits.get()
            
            # 计算需要的位数
            file_count = len(files)
            max_count = 10 ** digits - 1
            
            if file_count > max_count:
                # 自动扩展位数
                digits = len(str(file_count))
            
            for index, file_path in enumerate(files):
                file_ext = file_path.suffix
                new_name = f"{prefix}{index + 1:0{digits}d}{file_ext}"
                new_path = file_path.parent / new_name
                rename_list.append((file_path.name, new_name))
        
        else:
            # 特殊字符替换模式
            replace_char = self.replace_char.get()
            special_chars = ["-", ".", "_", " "]
            
            for file_path in files:
                file_name = file_path.stem
                file_ext = file_path.suffix
                
                # 替换特殊字符
                new_name = file_name
                for char in special_chars:
                    new_name = new_name.replace(char, replace_char)
                
                # 处理扩展名中的特殊字符（但保留最后一个点）
                if file_ext:
                    # 扩展名保持不变
                    final_name = new_name + file_ext
                else:
                    final_name = new_name
                
                # 避免空文件名
                if not final_name.strip():
                    final_name = f"file{file_ext}"
                
                rename_list.append((file_path.name, final_name))
        
        return rename_list
    
    def execute_rename(self):
        files = self.get_files_to_rename()
        if not files:
            messagebox.showinfo("信息", "没有找到符合条件的文件")
            return
        
        # 确认对话框
        if not messagebox.askyesno("确认", f"确定要重命名 {len(files)} 个文件吗？\n此操作不可撤销！"):
            return
        
        # 执行重命名
        success_count = 0
        error_count = 0
        errors = []
        
        if self.rename_mode.get() == "prefix":
            # 前缀+递增计数模式
            prefix = self.prefix.get()
            digits = self.digits.get()
            
            # 计算需要的位数
            file_count = len(files)
            max_count = 10 ** digits - 1
            
            if file_count > max_count:
                digits = len(str(file_count))
            
            for index, file_path in enumerate(files):
                try:
                    file_ext = file_path.suffix
                    new_name = f"{prefix}{index + 1:0{digits}d}{file_ext}"
                    new_path = file_path.parent / new_name
                    
                    # 检查目标文件是否存在
                    if new_path.exists():
                        errors.append(f"{file_path.name} -> 目标文件已存在")
                        error_count += 1
                        continue
                    
                    os.rename(file_path, new_path)
                    success_count += 1
                except Exception as e:
                    errors.append(f"{file_path.name} -> {str(e)}")
                    error_count += 1
        
        else:
            # 特殊字符替换模式
            replace_char = self.replace_char.get()
            special_chars = ["-", ".", "_", " "]
            
            for file_path in files:
                try:
                    file_name = file_path.stem
                    file_ext = file_path.suffix
                    
                    # 替换特殊字符
                    new_name = file_name
                    for char in special_chars:
                        new_name = new_name.replace(char, replace_char)
                    
                    # 处理扩展名
                    if file_ext:
                        final_name = new_name + file_ext
                    else:
                        final_name = new_name
                    
                    # 避免空文件名
                    if not final_name.strip():
                        final_name = f"file{file_ext}"
                    
                    new_path = file_path.parent / final_name
                    
                    # 如果文件名没有变化，跳过
                    if new_path == file_path:
                        continue
                    
                    # 检查目标文件是否存在
                    if new_path.exists():
                        errors.append(f"{file_path.name} -> 目标文件已存在")
                        error_count += 1
                        continue
                    
                    os.rename(file_path, new_path)
                    success_count += 1
                except Exception as e:
                    errors.append(f"{file_path.name} -> {str(e)}")
                    error_count += 1
        
        # 显示结果
        result_msg = f"重命名完成！\n成功: {success_count} 个文件"
        if error_count > 0:
            result_msg += f"\n失败: {error_count} 个文件"
            result_msg += "\n\n错误详情:\n" + "\n".join(errors[:10])
            if len(errors) > 10:
                result_msg += f"\n...还有 {len(errors) - 10} 个错误"
        
        messagebox.showinfo("结果", result_msg)


def main():
    root = tk.Tk()
    app = BatchRenameTool(root)
    root.mainloop()


if __name__ == "__main__":
    main()
