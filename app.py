import hashlib
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

# Global state
folder_path = None
duplicates = {}
scan_thread = None
stop_scan_flag = threading.Event()

def browse_folder():
    folder = filedialog.askdirectory()
    if folder:
        folder_path.set(folder)

def compute_file_hash(filepath, chunk_size=65536):
    """Compute MD5 hash quickly using larger chunks."""
    hasher = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(chunk_size):
                if stop_scan_flag.is_set():
                    return None
                hasher.update(chunk)
        return hasher.hexdigest()
    except (PermissionError, OSError):
        return None

def start_scan():
    global scan_thread
    folder = folder_path.get()
    if not folder or not Path(folder).exists():
        messagebox.showwarning("Invalid Path", "Please select a valid directory to scan.")
        return

    # Reset UI & Flags
    stop_scan_flag.clear()
    search_btn.config(state=tk.DISABLED)
    stop_btn.config(state=tk.NORMAL)
    remove_btn.config(state=tk.DISABLED)
    remove_all_btn.config(state=tk.DISABLED)
    tree.delete(*tree.get_children())
    duplicates.clear()

    scan_thread = threading.Thread(target=run_scan_process, args=(folder,), daemon=True)
    scan_thread.start()

def stop_scan():
    stop_scan_flag.set()
    status_var.set("Stopping scan...")
    stop_btn.config(state=tk.DISABLED)

def run_scan_process(folder_path_str):
    try:
        status_var.set("Phase 1/2: Collecting files and grouping by size...")
        size_map = {}
        file_count = 0

        for root_dir, _, files in os.walk(folder_path_str):
            if stop_scan_flag.is_set():
                break
            for file in files:
                if stop_scan_flag.is_set():
                    break
                filepath = os.path.join(root_dir, file)
                try:
                    file_size = os.path.getsize(filepath)
                    size_map.setdefault(file_size, []).append(filepath)
                    file_count += 1
                    if file_count % 100 == 0:
                        status_var.set(f"Scanning files... Found {file_count} files across sizes.")
                except (PermissionError, OSError):
                    continue

        if stop_scan_flag.is_set():
            root.after(0, scan_cancelled_ui)
            return

        # Keep only sizes with 2 or more files
        potential_dups = {sz: paths for sz, paths in size_map.items() if len(paths) > 1}
        total_candidates = sum(len(p) for p in potential_dups.values())

        if total_candidates == 0:
            root.after(0, lambda: finish_scan_ui({}))
            return

        status_var.set(f"Phase 2/2: Hashing {total_candidates} candidate files...")
        hash_map = {}
        processed = 0

        for size, paths in potential_dups.items():
            if stop_scan_flag.is_set():
                break
            for filepath in paths:
                if stop_scan_flag.is_set():
                    break
                
                # Update live progress showing current file being checked
                short_name = Path(filepath).name
                status_var.set(f"Hashing ({processed + 1}/{total_candidates}): {short_name}")
                
                file_hash = compute_file_hash(filepath)
                if file_hash:
                    hash_map.setdefault(file_hash, []).append((filepath, size))
                processed += 1

        if stop_scan_flag.is_set():
            root.after(0, scan_cancelled_ui)
            return

        final_dups = {h: items for h, items in hash_map.items() if len(items) > 1}
        root.after(0, lambda: finish_scan_ui(final_dups))

    except Exception as e:
        root.after(0, lambda: messagebox.showerror("Error", f"Scan error:\n{e}"))
        root.after(0, scan_cancelled_ui)

def scan_cancelled_ui():
    search_btn.config(state=tk.NORMAL)
    stop_btn.config(state=tk.DISABLED)
    status_var.set("Scan cancelled by user.")

def finish_scan_ui(found_duplicates):
    global duplicates
    duplicates = found_duplicates
    search_btn.config(state=tk.NORMAL)
    stop_btn.config(state=tk.DISABLED)

    total_dup_files = 0
    for file_hash, items in duplicates.items():
        for idx, (filepath, size) in enumerate(items):
            tree.insert("", tk.END, values=(filepath, f"{size:,}", file_hash), tags=('original' if idx == 0 else 'duplicate',))
            total_dup_files += 1

    tree.tag_configure('original', background='#e8f5e9')
    tree.tag_configure('duplicate', background='#ffebee')

    if total_dup_files > 0:
        remove_btn.config(state=tk.NORMAL)
        remove_all_btn.config(state=tk.NORMAL)
        status_var.set(f"Done! Found {len(duplicates)} duplicate groups ({total_dup_files} duplicate files).")
    else:
        status_var.set("Scan complete. No duplicates found.")
        messagebox.showinfo("Result", "No duplicate files found in the selected folder.")

def remove_selected():
    selected_items = tree.selection()
    if not selected_items:
        messagebox.showwarning("Selection Required", "Please select files from the list to delete.")
        return

    if not messagebox.askyesno("Confirm Deletion", f"Permanently delete {len(selected_items)} selected file(s)?"):
        return

    deleted_count = 0
    for item_id in selected_items:
        values = tree.item(item_id, "values")
        if values:
            filepath = values[0]
            try:
                os.remove(filepath)
                tree.delete(item_id)
                deleted_count += 1
            except Exception as e:
                messagebox.showerror("Error", f"Could not delete {filepath}:\n{e}")

    status_var.set(f"Successfully deleted {deleted_count} file(s).")

def remove_all_duplicates():
    if not duplicates:
        return

    if not messagebox.askyesno("Confirm Bulk Deletion", "Delete all duplicate copies, keeping only the first occurrence in each group?"):
        return

    deleted_count = 0
    items_to_remove = []

    for item_id in tree.get_children():
        tags = tree.item(item_id, "tags")
        if 'duplicate' in tags:
            values = tree.item(item_id, "values")
            filepath = values[0]
            try:
                os.remove(filepath)
                items_to_remove.append(item_id)
                deleted_count += 1
            except Exception as e:
                pass

    for item_id in items_to_remove:
        tree.delete(item_id)

    remove_btn.config(state=tk.DISABLED)
    remove_all_btn.config(state=tk.DISABLED)
    status_var.set(f"Bulk cleanup complete. Deleted {deleted_count} duplicate file(s).")

# Initialize Main Window (Procedural code without classes)
root = tk.Tk()
root.title("Duplicate File Finder & Remover")
root.geometry("1000x650")

style = ttk.Style()
if "clam" in style.theme_names():
    style.theme_use("clam")

folder_path = tk.StringVar()

# Main Layout
main_frame = ttk.Frame(root, padding=15)
main_frame.pack(fill=tk.BOTH, expand=True)

# Top Selection Frame
top_frame = ttk.Frame(main_frame)
top_frame.pack(fill=tk.X, pady=(0, 10))

ttk.Label(top_frame, text="Target Folder:", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))

folder_entry = ttk.Entry(top_frame, textvariable=folder_path, font=("Segoe UI", 10))
folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

browse_btn = ttk.Button(top_frame, text="Browse...", command=browse_folder)
browse_btn.pack(side=tk.LEFT)

# Action Buttons Frame
btn_frame = ttk.Frame(main_frame)
btn_frame.pack(fill=tk.X, pady=(0, 10))

search_btn = ttk.Button(btn_frame, text="Scan for Duplicates", command=start_scan)
search_btn.pack(side=tk.LEFT, padx=(0, 10))

stop_btn = ttk.Button(btn_frame, text="Stop Scan", command=stop_scan, state=tk.DISABLED)
stop_btn.pack(side=tk.LEFT, padx=(0, 10))

remove_btn = ttk.Button(btn_frame, text="Delete Selected", command=remove_selected, state=tk.DISABLED)
remove_btn.pack(side=tk.LEFT, padx=(0, 10))

remove_all_btn = ttk.Button(btn_frame, text="Delete All Duplicates (Keep First)", command=remove_all_duplicates, state=tk.DISABLED)
remove_all_btn.pack(side=tk.LEFT)

# Results Display Frame (Treeview with Scrollbar)
tree_frame = ttk.Frame(main_frame)
tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

columns = ("filepath", "size", "hash")
tree = ttk.Treeview(tree_frame, columns=columns, show="headings", selectmode="extended")
tree.heading("filepath", text="File Path")
tree.heading("size", text="Size (Bytes)")
tree.heading("hash", text="MD5 Hash")

tree.column("filepath", width=530, anchor=tk.W)
tree.column("size", width=120, anchor=tk.E)
tree.column("hash", width=250, anchor=tk.W)

scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# Status Bar
status_var = tk.StringVar(value="Ready. Select a folder and click 'Scan for Duplicates'.")
status_bar = ttk.Label(main_frame, textvariable=status_var, relief=tk.SUNKEN, anchor=tk.W, font=("Segoe UI", 9))
status_bar.pack(fill=tk.X, ipady=4)

if __name__ == "__main__":
    root.mainloop()
