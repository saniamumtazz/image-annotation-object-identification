"""
Image Annotation & Object Identification
=========================================
A beginner-friendly image labelling tool (similar in spirit to the work done in
ML Data Operations teams) built with Python + Streamlit.

What it does
------------
1. Upload JPG / JPEG / PNG images
2. Pick an object label (dropdown) or type a custom label
3. Draw a bounding box around the object (2 clicks, or sliders)
4. Save every box to a CSV file (data/annotations.csv)
5. View / delete annotation records
6. Run data-quality checks (missing labels, invalid coordinates, duplicates)
7. See a dashboard and download the CSV

Run it with:   streamlit run app.py
"""

import io
import os
from datetime import datetime

import cv2                      # OpenCV  -> draws the boxes on the image
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps  # Pillow  -> opens / validates images

# "Click on the image" mode needs a small extra package.
# If it is not installed, the app still works using sliders.
try:
    from streamlit_image_coordinates import streamlit_image_coordinates
    CLICK_MODE_AVAILABLE = True
except ImportError:
    CLICK_MODE_AVAILABLE = False


# ----------------------------------------------------------------------------
# 1. SETTINGS (change these if you want)
# ----------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "uploaded_images")   # uploaded images are saved here
DATA_DIR = os.path.join(BASE_DIR, "data")               # CSV file is saved here
CSV_PATH = os.path.join(DATA_DIR, "annotations.csv")

ALLOWED_TYPES = ["jpg", "jpeg", "png"]
CATEGORIES = ["car", "person", "bicycle", "bus", "motorcycle", "truck", "traffic light"]
CUSTOM_OPTION = "Other (type a custom label)"

COLUMNS = [
    "annotation_id", "image_name", "label",
    "x_min", "y_min", "x_max", "y_max",
    "image_width", "image_height", "created_at",
]
COORD_COLUMNS = ["x_min", "y_min", "x_max", "y_max"]

MAX_DISPLAY_WIDTH = 700   # width of the clickable image (click mode)

os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


# ----------------------------------------------------------------------------
# 2. HELPER FUNCTIONS (data handling)
# ----------------------------------------------------------------------------
def load_annotations():
    """Read the CSV file. If it does not exist yet, return an empty table."""
    if os.path.exists(CSV_PATH) and os.path.getsize(CSV_PATH) > 0:
        df = pd.read_csv(CSV_PATH, dtype={"label": str, "image_name": str})
        for column in COLUMNS:                 # make sure every column exists
            if column not in df.columns:
                df[column] = np.nan
        df["label"] = df["label"].fillna("")
        return df[COLUMNS]
    return pd.DataFrame(columns=COLUMNS)


def save_annotations(df):
    """Write the table back to the CSV file."""
    df.to_csv(CSV_PATH, index=False)


def next_annotation_id(df):
    """Give every new annotation a unique number (1, 2, 3 ...)."""
    if df.empty:
        return 1
    biggest = pd.to_numeric(df["annotation_id"], errors="coerce").max()
    return 1 if pd.isna(biggest) else int(biggest) + 1


def list_images():
    """Names of all images saved in the uploaded_images folder."""
    extensions = tuple("." + e for e in ALLOWED_TYPES)
    return sorted(f for f in os.listdir(IMAGE_DIR) if f.lower().endswith(extensions))


def load_image(image_name):
    """Open an image with Pillow (and fix phone-photo rotation)."""
    image = Image.open(os.path.join(IMAGE_DIR, image_name))
    image = ImageOps.exif_transpose(image)
    return image.convert("RGB")


def flash(message):
    """Store a message that is shown once after the page reloads."""
    st.session_state["flash"] = message


def show_flash():
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))


# ----------------------------------------------------------------------------
# 3. HELPER FUNCTIONS (drawing with OpenCV)
# ----------------------------------------------------------------------------
def draw_boxes(image, boxes, preview_box=None):
    """
    Draw saved boxes (green) and the box being drawn now (red) on the image.
    Returns a NumPy array (RGB) that Streamlit can display.
    """
    canvas = np.array(image).copy()
    thickness = max(2, image.width // 300)
    font_scale = max(0.5, image.width / 1000)

    for _, row in boxes.iterrows():
        try:
            x1, y1, x2, y2 = [int(row[c]) for c in COORD_COLUMNS]
        except (ValueError, TypeError):
            continue   # skip rows with broken coordinates
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (0, 200, 0), thickness)
        cv2.putText(canvas, str(row["label"]), (x1, max(y1 - 6, 15)),
                    cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 200, 0), thickness)

    if preview_box is not None:
        x1, y1, x2, y2 = preview_box
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (255, 0, 0), thickness)

    return canvas


# ----------------------------------------------------------------------------
# 4. DATA QUALITY CHECKS
# ----------------------------------------------------------------------------
def run_quality_checks(df, check_image_files=True):
    """
    Look at every annotation and collect problems.
    Returns a table with one row per problem found.
    """
    problems = []

    def add(index, row, text):
        problems.append({
            "csv_row": index + 2,   # +2 because row 1 of the CSV is the header
            "annotation_id": row["annotation_id"],
            "image_name": row["image_name"],
            "problem": text,
        })

    for index, row in df.iterrows():
        # Check 1: is the label present?
        label = "" if pd.isna(row["label"]) else str(row["label"]).strip()
        if label == "":
            add(index, row, "Missing label")

        # Check 2: are the coordinates valid numbers?
        coords = [pd.to_numeric(row[c], errors="coerce") for c in COORD_COLUMNS]
        if any(pd.isna(c) for c in coords):
            add(index, row, "Invalid coordinates (missing or not a number)")
        else:
            x1, y1, x2, y2 = coords
            if x1 < 0 or y1 < 0:
                add(index, row, "Invalid coordinates (negative value)")
            if x2 <= x1 or y2 <= y1:
                add(index, row, "Invalid coordinates (max must be larger than min)")
            width = pd.to_numeric(row["image_width"], errors="coerce")
            height = pd.to_numeric(row["image_height"], errors="coerce")
            if (pd.notna(width) and x2 > width) or (pd.notna(height) and y2 > height):
                add(index, row, "Box goes outside the image")

        # Check 3: does the image file still exist?
        if check_image_files and not os.path.exists(os.path.join(IMAGE_DIR, str(row["image_name"]))):
            add(index, row, "Image file not found")

    # Check 4: the same box saved twice for the same image
    if not df.empty:
        duplicated = df.duplicated(subset=["image_name", "label"] + COORD_COLUMNS, keep="first")
        for index in df.index[duplicated]:
            add(index, df.loc[index], "Duplicate annotation")

    return pd.DataFrame(problems, columns=["csv_row", "annotation_id", "image_name", "problem"])


def validate_new_box(label, box, width, height):
    """Check a box before saving it. Returns an error message or None."""
    if label == "":
        return "Please choose a category or type a custom label."
    if box is None:
        return "Please draw a box first (click two corners of the object)."
    x1, y1, x2, y2 = box
    if x2 <= x1 or y2 <= y1:
        return "Invalid box: the right/bottom value must be larger than the left/top value."
    if x1 < 0 or y1 < 0 or x2 > width or y2 > height:
        return "Invalid box: it goes outside the image."
    return None


# ----------------------------------------------------------------------------
# 5. BOUNDING BOX INPUT METHODS
# ----------------------------------------------------------------------------
def box_from_sliders(image, image_name, existing):
    """Method A: choose the box with four sliders and see a live preview."""
    width, height = image.size
    col1, col2 = st.columns(2)
    with col1:
        x_min = st.slider("Left edge (x_min)", 0, width, 0, key=f"xmin_{image_name}")
        y_min = st.slider("Top edge (y_min)", 0, height, 0, key=f"ymin_{image_name}")
    with col2:
        x_max = st.slider("Right edge (x_max)", 0, width, width // 2, key=f"xmax_{image_name}")
        y_max = st.slider("Bottom edge (y_max)", 0, height, height // 2, key=f"ymax_{image_name}")

    box = (x_min, y_min, x_max, y_max)
    st.image(draw_boxes(image, existing, box),
             caption="Green = saved boxes, Red = the box you are drawing now")
    return box


def box_from_clicks(image, image_name, existing):
    """Method B: click the top-left corner, then the bottom-right corner."""
    width, height = image.size
    state_key = f"clicks_{image_name}"
    if state_key not in st.session_state:
        st.session_state[state_key] = {"points": [], "last_click": None}
    state = st.session_state[state_key]
    points = state["points"]

    # Build the picture to show (saved boxes + current box / first point)
    preview = None
    if len(points) == 2:
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        preview = (min(xs), min(ys), max(xs), max(ys))
    canvas = draw_boxes(image, existing, preview)
    if len(points) == 1:
        cv2.circle(canvas, points[0], max(5, width // 150), (255, 0, 0), -1)

    if len(points) == 0:
        st.info("Click 1 of 2: click the TOP-LEFT corner of the object.")
    elif len(points) == 1:
        st.info("Click 2 of 2: click the BOTTOM-RIGHT corner of the object.")
    else:
        st.success("Box ready! Check the label below and press 'Add annotation'.")

    # Show the clickable image (scaled down if it is very wide)
    scale = min(1.0, MAX_DISPLAY_WIDTH / width)
    display = Image.fromarray(canvas).resize((int(width * scale), int(height * scale)))
    click = streamlit_image_coordinates(display, key=f"coords_{image_name}")

    # A new click arrived -> convert it to real image coordinates
    if click is not None and click != state["last_click"]:
        state["last_click"] = click
        factor = width / click["width"]
        x = min(max(int(click["x"] * factor), 0), width)
        y = min(max(int(click["y"] * factor), 0), height)
        if len(points) >= 2:
            state["points"] = [(x, y)]       # start a new box
        else:
            state["points"].append((x, y))
        st.rerun()

    if st.button("Clear clicks"):
        state["points"] = []
        st.rerun()

    return preview


# ----------------------------------------------------------------------------
# 6. PAGES
# ----------------------------------------------------------------------------
def page_home():
    st.title("🏷️ Image Annotation & Object Identification")
    st.write(
        "A simple tool to **label objects in images with bounding boxes**, check the "
        "quality of the labels and export the result as a CSV file. This is the same "
        "kind of workflow used in ML data operations to prepare training data for AI models."
    )

    st.subheader("How to use this app")
    st.markdown(
        """
        1. **📤 Upload Images** – add one or more JPG / PNG images.
        2. **✏️ Annotate Images** – choose a label, draw a box around the object, press *Add annotation*.
        3. **📋 Annotation Records** – review your labels, delete mistakes, download the CSV.
        4. **✅ Data Quality Check** – find missing labels and invalid boxes.
        5. **📊 Dashboard** – see totals, category counts and completion status.
        """
    )
    st.info("Use the menu on the left side to move between pages. Start with **Upload Images**.")

    df = load_annotations()
    col1, col2 = st.columns(2)
    col1.metric("Images uploaded", len(list_images()))
    col2.metric("Objects annotated", len(df))


def page_upload():
    st.header("📤 Upload Images")
    st.write("Upload JPG, JPEG or PNG images. You can select many files at once.")

    files = st.file_uploader("Choose images", type=ALLOWED_TYPES, accept_multiple_files=True)

    if files:
        saved = 0
        for f in files:
            try:
                Image.open(io.BytesIO(f.getvalue())).verify()   # is it a real image?
            except Exception:
                st.error(f"'{f.name}' is not a valid image and was skipped.")
                continue
            with open(os.path.join(IMAGE_DIR, os.path.basename(f.name)), "wb") as out:
                out.write(f.getvalue())
            saved += 1
        if saved:
            st.success(f"{saved} image(s) saved. Go to 'Annotate Images' to start labelling.")

        st.subheader("Preview of uploaded images")
        for f in files:
            st.image(f, caption=f.name)

    st.divider()
    images = list_images()
    st.subheader(f"Images stored in the project ({len(images)})")
    if not images:
        st.write("No images yet.")
        return
    st.write(", ".join(images))

    with st.expander("Remove an image"):
        to_remove = st.selectbox("Select image to remove", images)
        st.caption("This also deletes all annotations that belong to this image.")
        if st.button("Remove image"):
            os.remove(os.path.join(IMAGE_DIR, to_remove))
            df = load_annotations()
            save_annotations(df[df["image_name"] != to_remove])
            flash(f"Removed '{to_remove}' and its annotations.")
            st.rerun()


def page_annotate():
    st.header("✏️ Annotate Images")
    st.write("Pick an image, choose what the object is, draw a box around it and save it.")

    images = list_images()
    if not images:
        st.warning("There are no images yet. Please go to **Upload Images** first.")
        return

    image_name = st.selectbox("1. Choose an image", images)
    image = load_image(image_name)
    width, height = image.size
    annotations = load_annotations()
    existing = annotations[annotations["image_name"] == image_name]
    st.caption(f"Image size: {width} x {height} pixels  |  Annotations on this image: {len(existing)}")

    # --- Step 2: label -------------------------------------------------------
    st.subheader("2. Choose the object label")
    choice = st.selectbox("Object category", CATEGORIES + [CUSTOM_OPTION])
    custom_text = ""
    if choice == CUSTOM_OPTION:
        custom_text = st.text_input("Custom label", placeholder="for example: auto rickshaw")
    label = (custom_text if choice == CUSTOM_OPTION else choice).strip().lower()

    # --- Step 3: draw the box ----------------------------------------------
    st.subheader("3. Draw the bounding box")
    methods = ["Sliders (precise)"]
    if CLICK_MODE_AVAILABLE:
        methods.insert(0, "Click on the image (2 clicks)")
    else:
        st.caption("Tip: run `pip install streamlit-image-coordinates` to also get click-to-draw mode.")
    method = st.radio("Drawing method", methods, horizontal=True)

    if method.startswith("Click"):
        box = box_from_clicks(image, image_name, existing)
    else:
        box = box_from_sliders(image, image_name, existing)

    # --- Step 4: save ------------------------------------------------------
    st.subheader("4. Save the annotation")
    st.write(f"**Label:** {label if label else '(not selected)'}")
    if box is not None:
        st.write(f"**Box:** top-left = ({box[0]}, {box[1]}), bottom-right = ({box[2]}, {box[3]})")

    if st.button("➕ Add annotation", type="primary"):
        error = validate_new_box(label, box, width, height)
        if error:
            st.error(error)
        else:
            new_row = {
                "annotation_id": next_annotation_id(annotations),
                "image_name": image_name,
                "label": label,
                "x_min": box[0], "y_min": box[1], "x_max": box[2], "y_max": box[3],
                "image_width": width, "image_height": height,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            if annotations.empty:
                updated = pd.DataFrame([new_row], columns=COLUMNS)
            else:
                updated = pd.concat([annotations, pd.DataFrame([new_row])], ignore_index=True)
            save_annotations(updated)

            click_state = st.session_state.get(f"clicks_{image_name}")
            if click_state:
                click_state["points"] = []      # ready for the next box
            flash(f"Saved annotation #{new_row['annotation_id']}: {label}")
            st.rerun()


def page_records():
    st.header("📋 Annotation Records")
    df = load_annotations()
    if df.empty:
        st.info("No annotations yet. Go to **Annotate Images** to create some.")
        return

    names = ["All images"] + sorted(df["image_name"].dropna().unique().tolist())
    picked = st.selectbox("Filter by image", names)
    view = df if picked == "All images" else df[df["image_name"] == picked]

    st.write(f"Showing **{len(view)}** of **{len(df)}** annotations.")
    st.dataframe(view, hide_index=True)

    # --- Delete wrong annotations --------------------------------------
    st.subheader("Delete incorrect annotations")
    descriptions = {
        row["annotation_id"]: (
            f"#{row['annotation_id']} | {row['image_name']} | {row['label'] or '(no label)'} | "
            f"({row['x_min']}, {row['y_min']}) to ({row['x_max']}, {row['y_max']})"
        )
        for _, row in view.iterrows()
    }
    to_delete = st.multiselect("Select the records to delete", list(descriptions.keys()),
                               format_func=lambda i: descriptions[i])
    if st.button("🗑️ Delete selected records"):
        if not to_delete:
            st.warning("Please select at least one record.")
        else:
            save_annotations(df[~df["annotation_id"].isin(to_delete)])
            flash(f"Deleted {len(to_delete)} record(s).")
            st.rerun()

    # --- Export ----------------------------------------------------------
    st.subheader("Export")
    st.download_button(
        "⬇️ Download annotations as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="annotations.csv",
        mime="text/csv",
    )


def show_quality_report(df, check_image_files):
    """Show the quality check result for any annotation table."""
    problems = run_quality_checks(df, check_image_files)
    bad_rows = problems["csv_row"].nunique()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total annotated objects", len(df))
    col2.metric("Valid annotations", len(df) - bad_rows)
    col3.metric("Annotations with problems", bad_rows)

    if problems.empty:
        st.success("All checks passed: every annotation has a label and valid coordinates.")
    else:
        st.error(f"{len(problems)} problem(s) found in {bad_rows} annotation(s).")
        st.dataframe(problems, hide_index=True)
        st.caption("Fix them by deleting the wrong records on the 'Annotation Records' page and annotating again.")


def page_quality():
    st.header("✅ Data Quality Check")
    st.write(
        "Quality checks make sure the labels are usable for training an AI model. "
        "This page checks for: **missing labels**, **invalid coordinates** "
        "(missing, negative, max smaller than min, outside the image), "
        "**duplicate boxes** and **missing image files**."
    )

    df = load_annotations()
    if df.empty:
        st.info("No annotations to check yet.")
    else:
        show_quality_report(df, check_image_files=True)

    st.divider()
    st.subheader("Check any other annotation CSV file (optional)")
    st.caption(f"The file needs these columns: {', '.join(COLUMNS[:7])}")
    uploaded = st.file_uploader("Upload a CSV to check", type=["csv"], key="quality_csv")
    if uploaded is not None:
        external = pd.read_csv(uploaded, dtype={"label": str, "image_name": str})
        missing_cols = [c for c in COLUMNS[:7] if c not in external.columns]
        if missing_cols:
            st.error(f"These columns are missing: {', '.join(missing_cols)}")
        else:
            for column in COLUMNS:
                if column not in external.columns:
                    external[column] = np.nan
            external["label"] = external["label"].fillna("")
            show_quality_report(external[COLUMNS], check_image_files=False)


def page_dashboard():
    st.header("📊 Dashboard")
    images = list_images()
    df = load_annotations()

    annotated_images = sorted(set(df["image_name"].dropna()) & set(images))
    completion = len(annotated_images) / len(images) if images else 0.0

    col1, col2, col3 = st.columns(3)
    col1.metric("Total uploaded images", len(images))
    col2.metric("Total annotated objects", len(df))
    col3.metric("Images annotated", f"{len(annotated_images)} / {len(images)}")

    # --- Completion status ---------------------------------------------
    st.subheader("Annotation completion status")
    if not images:
        status = "No images uploaded"
    elif completion == 1:
        status = "Completed ✅"
    elif completion == 0:
        status = "Not started"
    else:
        status = "In progress 🔄"
    st.progress(completion)
    st.write(f"**{completion * 100:.0f}% complete**  -  Status: **{status}**")

    # --- Category-wise counts ------------------------------------------
    st.subheader("Category-wise annotation counts")
    if df.empty:
        st.info("No annotations yet.")
    else:
        labels = df["label"].fillna("").str.strip().replace("", "(missing label)")
        counts = labels.value_counts()
        st.bar_chart(counts)
        st.dataframe(counts.rename_axis("label").reset_index(name="count"), hide_index=True)

    # --- Status of each image ------------------------------------------
    if images:
        st.subheader("Status of each image")
        per_image = df["image_name"].value_counts()
        table = pd.DataFrame({
            "image_name": images,
            "boxes": [int(per_image.get(name, 0)) for name in images],
        })
        table["status"] = table["boxes"].apply(lambda n: "Annotated" if n > 0 else "Pending")
        st.dataframe(table, hide_index=True)


# ----------------------------------------------------------------------------
# 7. MAIN: sidebar navigation
# ----------------------------------------------------------------------------
PAGES = {
    "🏠 Home": page_home,
    "📤 Upload Images": page_upload,
    "✏️ Annotate Images": page_annotate,
    "📋 Annotation Records": page_records,
    "✅ Data Quality Check": page_quality,
    "📊 Dashboard": page_dashboard,
}


def main():
    st.set_page_config(page_title="Image Annotation Tool", page_icon="🏷️", layout="wide")

    st.sidebar.title("🏷️ Image Annotation")
    choice = st.sidebar.radio("Go to", list(PAGES.keys()))
    st.sidebar.divider()
    st.sidebar.caption(f"Images: {len(list_images())}  |  Annotations: {len(load_annotations())}")

    show_flash()
    PAGES[choice]()


if __name__ == "__main__":
    main()
