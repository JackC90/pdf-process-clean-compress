# PDF Scanned Book Optimizer

This Python utility transforms "muddy," gray, or noisy scanned PDFs into crisp, high-contrast black-and-white documents. It is specifically designed for scanned books to **remove background bleed-through** (text showing from the other side) and **drastically reduce file size** using 1-bit binarization.

## 🚀 Features

* **Adaptive Sharpening:** Uses Gaussian adaptive thresholding to distinguish text from shadows.
* **Artifact Removal:** Automatically filters out light-colored noise, paper texture, and "ghost" text.
* **Heavy Compression:** Converts pages to 1-bit depth, utilizing Flate/CCITT-style compression to minimize storage.
* **Batch Processing:** Processes an entire folder of PDFs in one command.
* **Resolution Scaling:** Adjustable quality settings to balance between file size and text clarity.

---

## 🛠 Installation


Once your virtual environment is activated, run this command:

```bash
pip install -r requirements.txt

```

---

#### 🛠 Setup (using requirements.txt)

1. **Create and Activate Environment**:
```bash
# Create
python -m venv pdf_env

# Activate (Windows)
pdf_env\Scripts\activate
# Activate (Mac/Linux)
source pdf_env/bin/activate

```


2. **Install Dependencies**:
```bash
pip install -r requirements.txt

```


3. **Run the Script**:
```bash
python clean_pdf.py --input input --output output --quality 1.0

```


---

## 📖 Usage

Place your PDF files in an `input` folder, then run the script using the virtual environment.

### Basic Command

```bash
pipenv run python clean_pdf.py --input input --output output --quality 1.0

```

### Command Line Arguments

| Argument | Long Form | Default | Description |
| --- | --- | --- | --- |
| `-i` | `--input` | `input` | Path to the folder containing source PDFs. |
| `-o` | `--output` | `output` | Path to the folder for processed PDFs. |
| `-q` | `--quality` | `2.0` | Resolution scale. `1.0` is original size; `2.0` is high-res. |
| `-h` | `--help` | N/A | Show the help message and exit. |

---

## 🧠 How It Works

The script follows a 4-step enhancement pipeline:

1. **Grayscale Conversion:** Drops unnecessary color data to focus on text contrast.
2. **Adaptive Thresholding:** Unlike global thresholding, this analyzes local "neighborhoods" (21x21 pixel blocks) to determine what is text and what is background. This is crucial for book spines where lighting is uneven.
3. **Binarization:** Every pixel is forced to either pure Black (`0`) or pure White (`255`).
4. **Flate Compression:** The resulting 1-bit image is packed into the PDF container. Because the background is now perfectly uniform white, the compression algorithm can store it with near-zero overhead.

---

## ⚠️ Troubleshooting

* **Text is too thin/disappearing:** Decrease the `Constant C` value in the script (currently `15`) to `10` or `5`.
* **Background is still "dirty":** Increase the `Constant C` value to `20` or `25`.
* **File size is still too large:** Ensure you are using `--quality 1.0`. Higher values increase the total pixel count significantly.

