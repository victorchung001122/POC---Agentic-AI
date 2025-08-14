# Agentic AI Platform - Proof of Concept

## Overview

This project is a proof-of-concept for an "Agentic AI" platform demonstrating how multiple AI agents can collaborate to perform complex tasks. It includes a sophisticated loan processing agent and a simpler general-purpose chatbot.

The platform is built using a microservices-style architecture where frontend chatbot applications communicate with backend services that provide access to tools and data.

## Architecture

The project is organized into three main directories:

-   `apps/`: Contains the frontend Gradio applications.
    -   `simple_chatbot/`: A general-purpose chatbot that can use Google search and a knowledge base.
    -   `loan_processing_agent/`: A more complex multi-agent system for handling a loan negotiation workflow.
-   `servers/`: Contains the backend services that provide tools to the agents. These are launched as subprocesses by the applications.
    -   `knowledge_base/`: A server that exposes tools for querying a local knowledge base of text and JSON files.
    -   Other servers for tasks like scheduling, math, etc.
-   `src/`: Contains shared source code, including the configuration management module.

The communication between the apps and servers is handled by the `langchain-mcp-adapters` library.

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <repository_directory>
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure API Keys:**
    -   Create a `.env` file by copying the example file:
        ```bash
        cp .env.example .env
        ```
    -   Open the `.env` file and fill in your API keys for the required services (DeepSeek, Google, etc.).

## Running the Applications

You can run either of the two chatbot applications.

### Simple Chatbot

To run the simple chatbot, execute the following command from the root of the project:

```bash
python apps/simple_chatbot/main.py
```

This will start a Gradio interface, and the application will automatically launch the required backend servers.

### Loan Processing Agent

To run the more advanced loan processing agent, execute:

```bash
python apps/loan_processing_agent/main.py
```

This will also start a Gradio interface and its required backend servers.

## Project Structure

```
.
├── apps/
│   ├── simple_chatbot/
│   └── loan_processing_agent/
├── servers/
│   ├── knowledge_base/
│   └── ... (other servers)
├── src/
│   └── config.py
├── .env.example
├── requirements.txt
└── README.md
```
