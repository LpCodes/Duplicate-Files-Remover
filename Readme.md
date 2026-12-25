# 📂 Duplicate File Remover

A high-performance, open-source desktop application designed to help you reclaim disk space by identifying and removing duplicate files. Built with Python and Tkinter, it features a fast, non-blocking UI for a seamless user experience.

![Duplicate File Remover Main Window](assets/main_window.png)

---

## 🚀 Key Features

*   **⚡ Lightning Fast Scanning**: Uses a two-step verification process (size pre-filtering followed by MD5 hashing) for rapid results.
*   **🧵 Responsive UI**: Built with background threading so the application remains responsive even during heavy disk scans.
*   **🛑 Scan Control**: Full control to pause or stop scans instantly.
*   **🎨 Intuitive Results**: Results are color-coded to easily distinguish originals from duplicates.
*   **🧹 Smart Deletion**: Select individual files or use bulk cleanup options.
*   **📦 Zero Dependencies**: Pure Python implementation—no `pip install` required!

---

## 📸 Screenshot

### Main Interface
![Main Window](assets/main_window.png)

---

## 💻 Quick Start

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/Duplicate-Files-Remover.git
    cd Duplicate-Files-Remover
    ```

2.  **Run the application**:
    ```bash
    python app.py
    ```

---

## ⚙️ How It Works

1.  **Size Filtering**: The application first groups files by size. If a file has a unique size, it cannot have duplicates, so it's ignored immediately.
2.  **MD5 Hashing**: For files with matching sizes, the application calculates an MD5 hash to confirm they are bit-for-bit identical.
3.  **Cleanup**: You are presented with a clear list of duplicates and can choose which copies to keep or delete.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request or open an Issue if you find any bugs or have ideas for new features.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
