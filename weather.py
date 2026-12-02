
import tkinter as tk
from tkinter import messagebox
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


def get_weather():
    city = city_entry.get().strip()

    if not city:
        messagebox.showwarning("Input Error", "Please enter city name")
        return

    if not API_KEY:
        messagebox.showerror("API Error", "API key not found in .env file")
        return

    search_button.config(state="disabled", text="Loading...")
    result_label.config(text="Fetching weather data...")
    forecast_label.config(text="")

    try:
        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        # Current weather request
        response = requests.get(
            CURRENT_URL,
            params=params,
            timeout=10
        )
        response.raise_for_status()

        data = response.json()

        city_name = data["name"]
        country = data["sys"]["country"]
        temperature = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        pressure = data["main"]["pressure"]
        wind = data["wind"]["speed"]
        description = data["weather"][0]["description"].title()

        result = f"""
        📍 {city_name}, {country}

        🌡 Temperature: {temperature} °C

        🤗 Feels Like: {feels_like} °C

        💧 Humidity: {humidity} %

        🌬 Wind Speed: {wind} m/s

        🌤 Weather: {description}

        📊 Pressure: {pressure} hPa
        """

        result_label.config(text=result)

        # 5-day / 3-hour forecast request
        forecast_response = requests.get(
            FORECAST_URL,
            params=params,
            timeout=10
        )
        forecast_response.raise_for_status()

        forecast_data = forecast_response.json()

        forecast_text = "NEXT WEATHER UPDATES\n\n"

        # Show next 5 forecast records
        for item in forecast_data["list"][:5]:
            date = item["dt_txt"]
            temp = item["main"]["temp"]
            condition = item["weather"][0]["description"].title()

            forecast_text += (
                f"{date}\n"
                f"Temperature: {temp} °C\n"
                f"Condition: {condition}\n\n"
            )

        forecast_label.config(text=forecast_text)

    except requests.exceptions.HTTPError as error:
        if response.status_code == 404:
            messagebox.showerror("Error", "City not found!")
        elif response.status_code == 401:
            messagebox.showerror(
                "API Error",
                "Invalid API key or API access not activated."
            )
        else:
            messagebox.showerror("API Error", str(error))

        result_label.config(text="Unable to fetch weather.")

    except requests.exceptions.RequestException:
        messagebox.showerror(
            "Connection Error",
            "Please check your internet connection."
        )
        result_label.config(text="Connection failed.")

    except (KeyError, IndexError, ValueError):
        messagebox.showerror(
            "Data Error",
            "Unexpected weather data received."
        )

    finally:
        search_button.config(state="normal", text="Search Weather")


# Main application window
root = tk.Tk()
root.title("Live Weather Application")
root.geometry("520x720")
root.configure(bg="#172554")
root.resizable(False, False)

title = tk.Label(
    root,
    text="🌤 WEATHER APP",
    font=("Arial", 24, "bold"),
    bg="#172554",
    fg="white"
)
title.pack(pady=20)

subtitle = tk.Label(
    root,
    text="Get Live Weather Information",
    font=("Arial", 12),
    bg="#172554",
    fg="#bfdbfe"
)
subtitle.pack()

city_entry = tk.Entry(
    root,
    font=("Arial", 15),
    justify="center",
    width=25
)
city_entry.pack(pady=20)
city_entry.insert(0, "Jabalpur")

search_button = tk.Button(
    root,
    text="Search Weather",
    font=("Arial", 12, "bold"),
    bg="#38bdf8",
    fg="#0f172a",
    command=get_weather,
    padx=20,
    pady=8
)
search_button.pack()

result_label = tk.Label(
    root,
    text="Enter a city to check weather",
    font=("Arial", 12),
    bg="#172554",
    fg="white",
    justify="left"
)
result_label.pack(pady=20)

forecast_label = tk.Label(
    root,
    text="",
    font=("Arial", 10),
    bg="#172554",
    fg="#bfdbfe",
    justify="left"
)
forecast_label.pack(pady=10)

root.mainloop()
