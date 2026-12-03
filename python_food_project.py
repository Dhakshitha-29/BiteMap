
from pathlib import Path
import html
import logging
import folium
import pandas as pd
from folium.plugins import MarkerCluster
from geopy.distance import geodesic
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ICON_DIR = BASE_DIR / "icons"
OUTPUT_FILE = BASE_DIR / "interactive_map.html"

# cordinates of PSG tech
USER_LOCATION = (11.0243, 77.0028)
USER_LABEL = "PSG TECH"
SEARCH_RADIUS_KM = 5.0
WALKING_SPEED_KMPH = 5.0


PLACE_FILES = {
    "cafe": DATA_DIR / "cafe.csv",
    "icecream": DATA_DIR / "icecream.csv",
    "mess": DATA_DIR / "mess.csv",
    "bakery": DATA_DIR / "bakery.csv",
    "restaurant": DATA_DIR / "restaurant.csv"
}
ICON_FILES = {
    "cafe": ICON_DIR / "cafe.png",
    "icecream": ICON_DIR / "icecream.png",
    "mess": ICON_DIR / "mess.png",
    "bakery": ICON_DIR / "bakery.png",
    "restaurant": ICON_DIR / "restaurant.png"
}
REQUIRED_COLUMNS = {"name", "latitude", "longitude"}
def load_places(file_path, place_type):

    if not file_path.exists():
        logging.warning("CSV file not found: %s", file_path)
        return pd.DataFrame(
            columns=["name", "latitude", "longitude"]
        )

    try:
        df = pd.read_csv(file_path)

    except (pd.errors.ParserError, UnicodeDecodeError, OSError) as error:
        logging.error("Could not read %s: %s", file_path.name, error)

        return pd.DataFrame(
            columns=["name", "latitude", "longitude"]
        )
    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        logging.error(
            "%s is missing columns: %s",
            file_path.name,
            ", ".join(sorted(missing_columns))
        )

        return pd.DataFrame(
            columns=["name", "latitude", "longitude"]
        )

    df = df.copy()
    df["name"] = df["name"].fillna("").astype(str).str.strip()
    df["latitude"] = pd.to_numeric(
        df["latitude"], errors="coerce"
    )

    df["longitude"] = pd.to_numeric(
        df["longitude"], errors="coerce"
    )
    df = df[
        (df["name"] != "")
        & df["latitude"].notna()
        & df["longitude"].notna()
        & df["latitude"].between(-90, 90)
        & df["longitude"].between(-180, 180)
    ].copy()

    df["place_type"] = place_type

    return df
def calculate_distance(place_location):

    return geodesic(
        USER_LOCATION,
        place_location
    ).km
def estimate_walking_time(distance_km):

    return (distance_km / WALKING_SPEED_KMPH) * 60
def create_place_popup(
    place_name,
    place_type,
    distance_km,
    walking_time
):

    safe_name = html.escape(str(place_name))
    safe_type = html.escape(place_type.capitalize())

    popup_html = f"""
    <div style="font-family: Arial; width: 190px;">

        <h4 style="margin-bottom: 8px;">
            {safe_name}
        </h4>

        <b>Category:</b> {safe_type}<br>

        <b>Distance:</b> {distance_km:.2f} km<br>

        <b>Estimated walking time:</b>
        {walking_time:.1f} minutes

    </div>
    """

    return folium.Popup(
        popup_html,
        max_width=280
    )

def create_place_icon(place_type):

    icon_path = ICON_FILES.get(place_type)

    if icon_path and icon_path.exists():

        return folium.CustomIcon(
            str(icon_path),
            icon_size=(30, 40)
        )

    return folium.Icon(
        color="gray",
        icon="info-sign"
    )

def add_category_to_map(map_object, place_type, file_path):

    df = load_places(file_path, place_type)

    category_layer = folium.FeatureGroup(
        name=place_type.capitalize(),
        show=True
    )

    marker_cluster = MarkerCluster()

    added_count = 0

    for _, row in df.iterrows():

        place_name = row["name"]

        place_location = (
            row["latitude"],
            row["longitude"]
        )
        try:

            distance_km = calculate_distance(
                place_location
            )

        except (ValueError, TypeError):

            logging.warning(
                "Skipping invalid location: %s",
                place_name
            )

            continue
        if distance_km > SEARCH_RADIUS_KM:
            continue

        walking_time = estimate_walking_time(
            distance_km
        )
        popup = create_place_popup(
            place_name,
            place_type,
            distance_km,
            walking_time
        )
        marker = folium.Marker(
            location=place_location,
            popup=popup,
            tooltip=place_name,
            icon=create_place_icon(place_type)
        )

        marker.add_to(marker_cluster)

        added_count += 1
    marker_cluster.add_to(category_layer)

    category_layer.add_to(map_object)

    print(
        f"{place_type.capitalize()}: "
        f"{added_count} places within "
        f"{SEARCH_RADIUS_KM} km"
    )

    return added_count
def create_map():

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s"
    )
    map_object = folium.Map(
        location=USER_LOCATION,
        zoom_start=15,
        control_scale=True,
        tiles=None
    )

    folium.TileLayer(
        tiles="https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png",
        attr="© OpenStreetMap contributors | Humanitarian OpenStreetMap Team",
        name="Humanitarian Map",
        subdomains=["a", "b", "c"],
        overlay=False,
        control=True
    ).add_to(map_object)
    folium.Marker(
        location=USER_LOCATION,
        popup=USER_LABEL,
        tooltip="Selected starting location",
        icon=folium.Icon(
            color="blue",
            icon="user",
            prefix="fa"
        )
    ).add_to(map_object)
    folium.Circle(
        location=USER_LOCATION,
        radius=SEARCH_RADIUS_KM * 1000,
        color="blue",
        fill=True,
        fill_opacity=0.06,
        tooltip=f"Search radius: {SEARCH_RADIUS_KM} km"
    ).add_to(map_object)

    total_places = 0
    for place_type, file_path in PLACE_FILES.items():

        total_places += add_category_to_map(
            map_object,
            place_type,
            file_path
        )
    folium.LayerControl(
        collapsed=False
    ).add_to(map_object)

    map_object.save(str(OUTPUT_FILE))

    print("\nMap successfully created!")

    print(
        f"Total places displayed: {total_places}"
    )

    print(
        f"Saved at: {OUTPUT_FILE}"
    )
if __name__ == "__main__":

    create_map()
