import streamlit as st
import pandas as pd
import plotly.express as px

import tempfile
import os

from ultralytics import YOLO

from vehicle_detection import process_video


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Traffic Management",
    page_icon="🚦",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.main {
    background-color: #101820;
}

h1 {
    color: #00D4FF;
}

.metric-card {
    background-color: #1E293B;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LOAD YOLO MODEL ----------------

@st.cache_resource
def load_model():

    return YOLO("yolo26n.pt")


# ---------------- HEADER ----------------

st.title("🚦 Smart Traffic Management System")

st.markdown(
    "### AI-Based Vehicle Detection and Traffic Monitoring"
)

st.write(
    "Upload a traffic video to detect vehicles, "
    "calculate traffic density and recommend signal timing."
)


# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙️ Settings")

confidence = st.sidebar.slider(
    "Detection confidence",
    0.10,
    0.90,
    0.25,
    0.05
)

max_frames = st.sidebar.slider(
    "Maximum frames to process",
    100,
    2000,
    500,
    100
)


# ---------------- VIDEO UPLOAD ----------------

uploaded_file = st.file_uploader(
    "Upload Traffic Video",
    type=["mp4", "avi", "mov", "mkv"]
)


if uploaded_file is not None:

    st.video(uploaded_file)

    if st.button("🚀 Start Traffic Analysis", type="primary"):

        input_path = None
        output_path = None

        try:

            # Save uploaded video temporarily
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".mp4"
            ) as temp_input:

                temp_input.write(uploaded_file.getbuffer())

                input_path = temp_input.name

            output_path = tempfile.mktemp(suffix=".mp4")

            with st.spinner("Loading YOLO model..."):

                model = load_model()

            # Use the confidence selected in sidebar
            model.overrides["conf"] = confidence

            progress_bar = st.progress(0)

            status = st.empty()

            def update_progress(frame):

                progress_bar.progress(
                    min(frame / max_frames, 1.0)
                )

                status.write(
                    f"Processing frame: {frame}"
                )

            # Process video
            with st.spinner("AI is detecting vehicles..."):

                df = process_video(
                    model,
                    input_path,
                    output_path,
                    max_frames=max_frames,
                    progress_callback=update_progress
                )

            st.success("Traffic analysis completed!")

            # ---------------- RESULTS ----------------

            st.header("📊 Traffic Analysis Results")

            total_frames = len(df)

            average_vehicles = df["Total Vehicles"].mean()

            peak_vehicles = df["Total Vehicles"].max()

            total_detections = df["Total Vehicles"].sum()

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Processed Frames",
                total_frames
            )

            col2.metric(
                "Average Vehicles / Frame",
                round(average_vehicles, 2)
            )

            col3.metric(
                "Peak Vehicles / Frame",
                int(peak_vehicles)
            )

            col4.metric(
                "Total Frame Detections",
                int(total_detections)
            )

            # ---------------- VEHICLE COUNTS ----------------

            st.subheader("🚗 Vehicle Distribution")

            vehicle_data = pd.DataFrame({
                "Vehicle": [
                    "Cars",
                    "Motorcycles",
                    "Buses",
                    "Trucks"
                ],

                "Detections": [
                    int(df["Cars"].sum()),
                    int(df["Motorcycles"].sum()),
                    int(df["Buses"].sum()),
                    int(df["Trucks"].sum())
                ]
            })

            col1, col2 = st.columns(2)

            with col1:

                fig = px.pie(
                    vehicle_data,
                    names="Vehicle",
                    values="Detections",
                    title="Vehicle Distribution",
                    hole=0.4
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with col2:

                fig = px.bar(
                    vehicle_data,
                    x="Vehicle",
                    y="Detections",
                    title="Vehicle Count",
                    color="Vehicle"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # ---------------- TRAFFIC DENSITY ----------------

            st.subheader("🚦 Traffic Density")

            density_data = (
                df["Traffic Density"]
                .value_counts()
                .reset_index()
            )

            density_data.columns = [
                "Density",
                "Frames"
            ]

            fig = px.bar(
                density_data,
                x="Density",
                y="Frames",
                color="Density",
                title="Traffic Density Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # ---------------- SIGNAL RECOMMENDATION ----------------

            st.subheader("🚥 Signal Timing Recommendation")

            average_density = (
                df["Traffic Density"]
                .mode()
                .iloc[0]
            )

            recommended_time = int(
                df["Suggested Green Time"].median()
            )

            st.info(
                f"Most frequent traffic density: {average_density}"
            )

            st.success(
                f"Recommended green signal duration: "
                f"{recommended_time} seconds"
            )

            # ---------------- PROCESSED VIDEO ----------------

            st.subheader("🎥 AI Processed Traffic Video")

            with open(output_path, "rb") as video_file:

                video_bytes = video_file.read()

            st.video(video_bytes)

            st.download_button(
                "Download Processed Video",
                data=video_bytes,
                file_name="processed_traffic.mp4",
                mime="video/mp4"
            )

            # ---------------- DATA TABLE ----------------

            st.subheader("📋 Traffic Analysis Data")

            st.dataframe(
                df,
                use_container_width=True
            )

            # ---------------- CSV DOWNLOAD ----------------

            csv_data = df.to_csv(index=False)

            st.download_button(
                "Download Traffic Report CSV",
                data=csv_data,
                file_name="traffic_report.csv",
                mime="text/csv"
            )

        except Exception as e:

            st.error(f"Error: {e}")

        finally:

            if input_path and os.path.exists(input_path):
                os.remove(input_path)

            if output_path and os.path.exists(output_path):
                os.remove(output_path)

else:

    st.info("Please upload a traffic video to begin.")