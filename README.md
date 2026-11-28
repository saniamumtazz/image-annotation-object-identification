# 🏷️ Image Annotation & Object Identification

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Image%20Processing-5C3EE8?logo=opencv&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-Images-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

A beginner-friendly **image annotation tool** built with **Python, Streamlit, OpenCV and Pillow**.
Users upload images, label objects (car, person, bicycle, bus, motorcycle or a custom label),
draw **bounding boxes**, run **data-quality checks**, and export everything as a **CSV file**.

This mirrors the basic workflow of an **ML Data Operations / AI data labelling** team:
*collect data → label it → check the quality of the labels → deliver the dataset.*

---

## ✨ Features

| # | Feature | What it does |
|---|---------|--------------|
| 1 | Image upload | Upload JPG / JPEG / PNG images (many at once) and preview them |
| 2 | Object identification | Dropdown with common categories + custom label option |
| 3 | Bounding boxes | Draw a box with **2 clicks** on the image, or with **4 sliders**; live preview using OpenCV |
| 4 | Annotation records | Table with image name, label and box coordinates; delete wrong records |
| 5 | Data quality check | Missing labels, invalid coordinates, boxes outside the image, duplicates, missing image files, total count |
| 6 | CSV export | One-click download of all annotations |
| 7 | Dashboard | Total images, total objects, category-wise counts, completion status, per-image status |

---

## 📸 Screenshots

**Annotated output** (bounding boxes and labels drawn by the app's OpenCV code on the included sample images):

![Annotated sample images](screenshots/annotated-output.png)

<!-- Add your own app screenshots after running the app, for example:
![Annotate page](screenshots/annotate-page.png)
![Dashboard](screenshots/dashboard.png)
-->

An example of the exported file is in [`sample_output/annotations_example.csv`](sample_output/annotations_example.csv).

---

## 📁 Project structure

```
image-annotation-project/
├── app.py                      # The complete Streamlit application
├── requirements.txt            # Python libraries to install
├── README.md                   # This file
├── generate_sample_images.py   # Creates 3 practice images for testing
├── LICENSE                     # MIT license
├── .gitignore                  # Files Git should not upload
├── screenshots/                # Images used in this README
├── sample_output/              # Example of the exported CSV
├── sample_images/              # (created by the script above) practice images
├── uploaded_images/            # (auto-created) images you upload in the app
└── data/
    └── annotations.csv         # (auto-created) all saved annotations
```

### Purpose of each file

- **`app.py`** – The whole application. It contains the helper functions (reading/writing the CSV,
  drawing boxes with OpenCV, quality checks) and the six pages (Home, Upload, Annotate, Records,
  Data Quality, Dashboard). Read it from top to bottom; it is split into numbered sections with comments.
- **`requirements.txt`** – List of libraries (`streamlit`, `opencv-python-headless`, `pillow`, `pandas`,
  `numpy`, `streamlit-image-coordinates`). `pip install -r requirements.txt` installs all of them.
- **`README.md`** – Documentation: what the project is, how to install and run it, how to test it.
- **`generate_sample_images.py`** – Draws three simple street-scene images (cars, people, bus, bicycle,
  motorcycle) so you can try the app immediately, without downloading a dataset.
- **`uploaded_images/`** and **`data/annotations.csv`** – Created automatically when you use the app.

---

## 🛠️ Installation (step by step)

**Requirements:** Python 3.9 or newer. Check with `python --version` (or `python3 --version`).

1. **Open a terminal** (Command Prompt / PowerShell on Windows, Terminal on Mac/Linux) and go to the project folder:
   ```bash
   cd image-annotation-project
   ```

2. **Create a virtual environment** (recommended, keeps libraries separate):
   ```bash
   python -m venv venv
   ```

3. **Activate it:**
   - Windows: `venv\Scripts\activate`
   - Mac / Linux: `source venv/bin/activate`

4. **Install the libraries:**
   ```bash
   pip install -r requirements.txt
   ```

5. **(Optional) Create the sample images:**
   ```bash
   python generate_sample_images.py
   ```

## ▶️ Run the app

```bash
streamlit run app.py
```

Your browser opens automatically at `http://localhost:8501`. To stop the app, press `Ctrl + C` in the terminal.

---

## 🧭 How to use the app

1. **Upload Images** – choose images from `sample_images/` (or your own).
2. **Annotate Images**
   - Select an image.
   - Choose a category, or select *Other* and type a custom label (labels are saved in lowercase so
     "Car" and "car" are counted together).
   - Draw the box:
     - *Click mode*: click the **top-left** corner, then the **bottom-right** corner of the object.
     - *Slider mode*: move the four sliders until the red box fits the object.
   - Press **Add annotation**. The box turns green and is saved to `data/annotations.csv`.
   - Repeat for every object in the image.
3. **Annotation Records** – review the table, delete mistakes, **download the CSV**.
4. **Data Quality Check** – see if every annotation is valid.
5. **Dashboard** – see totals, category counts and completion status.

### CSV format

| Column | Meaning |
|--------|---------|
| `annotation_id` | Unique number of the annotation |
| `image_name` | Image file the box belongs to |
| `label` | Object label (e.g. `car`) |
| `x_min`, `y_min` | Top-left corner of the box (pixels) |
| `x_max`, `y_max` | Bottom-right corner of the box (pixels) |
| `image_width`, `image_height` | Size of the image (used to check the box is inside it) |
| `created_at` | Date and time the annotation was saved |

---

## 🧪 Testing the project

### Option A – Generated sample images (fastest)
Run `python generate_sample_images.py`, then upload the 3 files in `sample_images/`. Try to label every
car, person, bus, bicycle and motorcycle in each image (10 objects in total).

### Option B – Real images
Free sources: [Pexels](https://www.pexels.com), [Unsplash](https://unsplash.com),
[Kaggle datasets](https://www.kaggle.com/datasets) (search "traffic" or "vehicle detection") or the
[COCO dataset](https://cocodataset.org). Download 5–10 street/traffic photos and upload them.

### Test the data quality checker
The app prevents most mistakes when you annotate, so to *see* the checker find errors:

1. Annotate a few objects, then stop the app.
2. Open `data/annotations.csv` in Excel / Notepad and make mistakes on purpose, e.g.
   - delete a value in the `label` column (missing label),
   - type `-20` in an `x_min` cell (negative coordinate),
   - make an `x_max` smaller than its `x_min` (invalid box).
3. Save the file, run the app again and open **Data Quality Check**. Each problem is listed with its CSV row number.

You can also upload any other CSV in the "Check any other annotation CSV" section of that page.

---

## 💼 Relevance to ML Data Operations

| Skill demonstrated | Where in the project |
|--------------------|----------------------|
| Image labelling / object identification | Annotate page, label categories |
| Bounding box annotation | Click / slider drawing, coordinates stored as `x_min, y_min, x_max, y_max` |
| Label consistency | Fixed category list, lowercase normalisation of custom labels |
| Data quality checking (QA) | Missing-label, invalid-coordinate, out-of-image and duplicate checks |
| Handling structured data | CSV storage with pandas, export and import |
| Tracking progress | Dashboard with completion status |

### Resume description (edit to match your own work)

**Image Annotation & Object Identification** – *Python, Streamlit, OpenCV, Pillow, pandas*
- Built a Streamlit web app for labelling objects (cars, people, bicycles, buses, motorcycles) in images using bounding boxes, with annotations stored in CSV format.
- Implemented data-quality validation for missing labels, invalid or out-of-bounds coordinates and duplicate boxes.
- Created a dashboard showing annotated object counts, category-wise distribution and annotation completion status, plus CSV export of the labelled data.

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| `streamlit: command not found` | Activate the virtual environment, or run `python -m streamlit run app.py` |
| Click mode not shown | Run `pip install streamlit-image-coordinates` and restart the app (sliders always work) |
| Wrong box position on a huge image | Use slider mode, or resize the image to about 1500 px wide before uploading |
| Want to start fresh | Stop the app, delete the `uploaded_images/` folder and `data/annotations.csv` |

---

## 🚀 Ideas to extend the project

- Add multiple boxes per label colour and a legend
- Export in YOLO or COCO JSON format
- Add an "annotator name" column and a reviewer approval status
- Calculate agreement between two annotators (inter-annotator agreement)
- Add polygon or keypoint annotation
