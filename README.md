# BiteMap
# BiteRadar – Food Discovery Around You

BiteRadar is a Python project that helps users explore food places around a selected location. It displays nearby cafes, restaurants, bakeries, messes, and ice cream shops on an interactive map.

The idea behind this project is to make it easier to discover food places based on their location and distance, without having to search for each place individually.

## Features

- Displays nearby cafes, restaurants, bakeries, messes, and ice cream shops.
- Shows food locations on an interactive map.
- Calculates the distance between each place and the selected location.
- Provides an estimated walking time based on distance.
- Organizes locations into different food categories.
- Displays places within a 5 km search radius.

## Technologies Used

- Python
- Pandas
- Folium
- Geopy
- OpenStreetMap

## Project Structure

```text
BiteMap/
│
├── data/
│   ├── cafe.csv
│   ├── icecream.csv
│   ├── mess.csv
│   ├── bakery.csv
│   └── restaurant.csv
│
├── icons/
│
├── python_food_project.py
├── interactive_map.html
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Dhakshitha-29/BiteMap.git
```

### 2. Navigate to the project folder

```bash
cd BiteMap
```

### 3. Install the required libraries

```bash
pip install pandas folium geopy
```

### 4. Run the project

```bash
python python_food_project.py
```

### 5. View the map

After running the program, open `interactive_map.html` in your browser to explore the food locations.

## How It Works

The project uses CSV files to store the names and geographical coordinates of different food places. Python reads and processes this information using Pandas.

Geopy is used to calculate the distance between each place and the selected starting location. An approximate walking time is then calculated based on the distance.

Folium is used to display the locations on an interactive map, with separate markers for different food categories.

The current reference location is PSG Tech, Coimbatore.

## Learning

While working on this project, I got to explore geographical data, CSV file handling, distance calculations, and interactive map development. It also helped me understand how different Python libraries can be combined to build a practical application.

## Future Improvements

- Allow users to select their own starting location.
- Add more food places and categories.
- Include search and filtering options.
- Add ratings and reviews for listed places.
- Improve the overall map interface.
