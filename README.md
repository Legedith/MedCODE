# MedDRA Coding Assistant

This project is a web-based application that uses Large Language Models (LLMs) to suggest MedDRA codes based on a patient's medical narrative. It allows users to select multiple LLMs from OpenRouter, queries them concurrently, and presents an aggregated result showing the level of consensus among the models.

## Features

-   **Web-based UI:** Simple interface to enter a medical narrative.
-   **Configurable LLMs:** Choose from a list of supported OpenRouter models for each query.
-   **Concurrent API Calls:** Efficiently queries multiple LLMs at once.
-   **Consensus Reporting:** Aggregates results to show a confidence score for each suggested MedDRA Preferred Term (PT).
-   **Detailed Breakdown:** Displays the raw response from each individual LLM for transparency.

## Project Structure

-   `main.py`: The main FastAPI application file. It handles HTTP requests, serves the frontend, and processes LLM results.
-   `llm.py`: A module dedicated to handling all interactions with the OpenRouter API.
-   `static/index.html`: The single-page frontend for the application, containing all necessary HTML, CSS, and JavaScript.
-   `.env`: A file to store your OpenRouter API key.
-   `README.md`: This file.

## Setup and Installation

### Prerequisites

-   Python 3.8+
-   `uv`: This project uses `uv` for package and virtual environment management. You can install it by following the official instructions: [https://github.com/astral-sh/uv](https://github.com/astral-sh/uv)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Create a Virtual Environment

Use `uv` to create and activate a virtual environment.

```bash
uv venv
source .venv/bin/activate
```

### 3. Install Dependencies

Install the required Python packages using `uv`.

```bash
uv pip install -r requirements.txt
```
*(Note: I will create the `requirements.txt` file in the next step.)*

### 4. Set Up Environment Variables

Create a `.env` file in the root of the project directory. This file will hold your API key.

```
OPENROUTER_API_KEY="YOUR_API_KEY_HERE"
```

Replace `"YOUR_API_KEY_HERE"` with your actual API key from [OpenRouter](https://openrouter.ai/).

## How to Run the Application

Once the setup is complete, you can run the FastAPI application using `uvicorn`.

```bash
uvicorn main:app --reload
```

The application will be available at `http://127.0.0.1:8000`. Open this URL in your web browser to use the MedDRA Code Assistant.