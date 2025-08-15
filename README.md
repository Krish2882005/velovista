# 🚴 VeloVista

A modern web application to sync, analyze, and visualize your Strava cycling activities. Your ride's highlights — no helmet required.

<img src="./docs/images/ride-analysis.png" alt="VeloVista Ride Analysis Screenshot" style="width:75%;">

---

## ✨ Features

* **Secure Strava OAuth2 Authentication**: Connect your Strava account safely.
* **One-Click Activity Sync**: Pull your latest activities directly from the Strava API.
* **Interactive Ride Analysis**: View detailed charts for your speed and elevation profiles over the course of a ride.
* **Efficient Data Fetching**: Asynchronous background jobs using Celery and Redis handle fetching detailed ride data without blocking the UI.
* **Modern UI**: A clean, responsive, and minimalist interface built with Tailwind CSS.

---

## 🛠️ Tech Stack

* **Backend**: Python 3.11, FastAPI, SQLAlchemy, Alembic
* **Frontend**: Vanilla JavaScript, ApexCharts.js, Tailwind CSS
* **Database**: PostgreSQL
* **Async Tasks & Caching**: Celery, Redis
* **Containerization**: Docker & Docker Compose
* **Dependency Management**: PDM

---

## 🚀 Getting Started

To get a local copy up and running, follow these steps.

### Prerequisites

* **Docker** and **Docker Compose**
* A **Strava Account**

### Installation

1.  **Clone the Repository**
    ```sh
    git clone https://github.com/Krish2882005/velovista.git
    cd velovista
    ```

2.  **Set up Strava API Credentials**
    * Go to your Strava API Settings: [https://www.strava.com/settings/api](https://www.strava.com/settings/api)
    * Create a new application.
    * Set the **Authorization Callback Domain** to `localhost`.
    * You will get a `Client ID` and a `Client Secret`. You'll need these in the next step.

3.  **Configure Environment Variables**
    * Create your environment file by copying the existing example:
        ```sh
        cp .env.example .env
        ```
    * Open the new `.env` file and add your Strava `Client ID` and `Client Secret`. Ensure the other variables are set as needed.

4.  **Build and Run the Application**
    This single command will build the Docker images, create the database tables with Alembic, and start all the services.
    ```sh
    docker-compose up --build
    ```

---

## 🔧 Usage

1.  Open your browser and navigate to `http://localhost:8000`.
2.  Click **"Connect with Strava"** and authorize the application.
3.  You will be redirected to your dashboard. Click **"Sync Activities"** to fetch your rides.
4.  Click **"View Analysis"** on any activity to see the detailed charts.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
