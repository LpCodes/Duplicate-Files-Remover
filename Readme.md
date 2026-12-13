# 📂 Duplicate File Remover

A sleek, high-performance desktop application for effortlessly scan, identify, and remove duplicate files using size pre-filtering and MD5 hashing.

---

## ✨ Features

- ⚡ **Lightning Fast**: Two-step scanning process groups files by size before computing MD5 hashes.
- 🧵 **Non-Blocking UI**: Background threading keeps the interface completely responsive during deep directory scans.
- 🛑 **Scan Control**: Instantly cancel an active scan at any time with the **Stop Scan** button.
- 🎨 **Visual Organization**: Color-coded results clearly distinguish original files from duplicate copies.
- 🧹 **Flexible Deletion**: Select individual files to delete or perform a one-click bulk cleanup.
- 📦 **Zero Dependencies**: Relies entirely on Python's standard library.

---

## 🚀 Requirements

- **Python 3.10+**
- No external packages or installations required.

---

## 💻 Usage

Run the GUI application from your terminal:

```bash
python app.py
```

1. Click **📁 Browse...** to select your target directory.
2. Click **🔍 Scan for Duplicates** to begin analyzing.
3. Review the results and click **🗑️ Delete Selected** or **🧹 Delete All Duplicates**.
