# Chatbot-Basic Overview

## 1. Introduction

Chatbot-Basic is an AI-powered conversational chatbot built using Google's Gemini API. It uses a two-stage processing architecture to handle user messages, maintain conversational context, and generate relevant responses.

Unlike a basic chatbot that directly sends every user message to an LLM, Chatbot-Basic introduces a **Context Rewriting mechanism** to combine previous conversational information with the latest user message before generating an answer.

The system consists of two main components:

- **Context Rewriting:** An LLM processes previous conversational context and the latest user message to produce an updated, self-contained prompt.
- **Answer Generation:** Another LLM receives the rewritten prompt and generates the final response.

Each component can use a separate Gemini model and API key, allowing independent configuration of their generation parameters.

## 2. System Architecture

Chatbot-Basic follows a sequential two-stage processing pipeline:

```text
              User Message
                   |
                   v
          Check Conversation History
                   |
          +--------+--------+
          |                 |
     No History        Has History
          |                 |
          |                 v
          |          Context Rewriting
          |                 |
          |                 v
          |          Updated Prompt
          |                 |
          +--------+--------+
                   |
                   v
           Answer Generation
                   |
                   v
             Final Response
                   |
                   v
              ChatbotResponse
```

## 3. Core Components

### 3.1. Context Rewriting

The Context Rewriting component is responsible for understanding the relationship between the latest user message and previous conversational context.

We use SYSTEM_INSTRUCTION for the prompt rewrite:
``` 
You are a conversation context rewriting component. 

Your task is to rewrite the previous conversation context into a 
self-contained prompt for another language model. 

You will receive: 
1. Previous rewritten context. 
2. Previous assistant answer. 
3. Latest user messages. 

Your requirements: 
- Preserve the user's original intent. 
- Preserve all relevant facts, constraints, requirements, and decisions. 
- Resolve ambiguous references using the previous context. 
- Remove irrelevant conversational details. 
- Avoid repeating unnecessary information. 
- Do not invent information or change the user's meaning. 
- Preserve code, technical terms, and important values ​​when relevant. 
- Make the latest user request the primary focus. 
- Include enough context for another model to answer without 
accessing the original conversation history. 

Do not answer the user's question. 
Only return the rewritten prompt.
```

It receives three inputs:

- **Previous Rewritten Context (`old_prompt`):** The context established by previous rewriting operations.
- **Previous Assistant Answer (`old_answer`):** The assistant's response to the previous user message.
- **Latest User Message (`question`):** The user's current message.

These inputs are combined and sent to the rewrite LLM along with a dedicated system instruction.

The rewrite model analyzes the conversation and produces an updated prompt that preserves relevant historical information while incorporating the latest user request.

The resulting prompt is intended to be self-contained, allowing the answer generation model to understand the current request without receiving the entire conversation history.

**Output:**
- Updated prompt (`new_prompt`)
- Token usage (`total_tokens`)
- Original inputs for tracking and debugging purposes

### 3.2. Answer Generation

The Answer Generation component receives the prompt produced by the Context Rewriting component.

If no previous conversation history is available, the original user question is sent directly to the generation model.

The generation model processes the prompt using its dedicated system instruction and generation configuration.

We use SYSTEM_INSTRUCTION for answer generation:
``` 
You are a helpful AI assistant. 

Answer the user's latest request based on the provided context. 

Requirements: 
- If information is insufficient, clearly state the limitation. 
- Respond in the same language as the user's latest request, 
unless the user explicitly requests another language.
```

It then returns the final response to the user.

**Output:**
- Input prompt
- Generated answer
- Token usage

## 4. Conversation Workflow

Chatbot-Basic supports two conversation scenarios.

### Scenario 1: First Message

When a user sends the first message, there is no previous conversational context to rewrite.

The system directly forwards the user's question to the answer generation model.

```text
User: "What is Machine Learning?"
             |
             v
      Answer Generation
             |
             v
Assistant: "Machine Learning is..."
```

### Scenario 2: Follow-up Message

When a user sends a follow-up message, the system uses the Context Rewriting component before generating an answer.

For example:

**Step 1: Initial Message**

```text
User: "What is Machine Learning?"

Assistant: "Machine Learning is a field of AI..."
```

**Step 2: Follow-up Message**

```text
User: "What are its main types?"
```

**Step 3: Context Rewriting**

The rewrite model receives:

- Previous rewritten context: "What is Machine Learning?"
- Previous assistant answer: "Machine Learning is a field of AI..."
- Latest user message: "What are its main types?"

It generates an updated prompt that combines the relevant historical information with the latest question.

Example:

```text
Explain the main types of Machine Learning,
including supervised learning, unsupervised
learning, and reinforcement learning.
```

**Step 4: Answer Generation**

The generation model receives the updated prompt and produces the final answer.

```text
Assistant: "The main types of Machine Learning are..."
```

The updated prompt and generated answer can then be stored and reused in the next conversation turn.

## 5. Configuration

Chatbot-Basic provides independent configuration for its rewriting and generation models.

| Parameter | Description |
|---|---|
| `llm_api_key` | API key for the answer generation model |
| `llm_model` | Model used for answer generation |
| `llm_rewrite_api_key` | API key for the context rewriting model |
| `llm_rewrite_model` | Model used for context rewriting |
| `rewrite_max_output_tokens` | Maximum output tokens for rewriting |
| `rewrite_temperature` | Temperature setting for rewriting |
| `generation_max_output_tokens` | Maximum output tokens for answer generation |
| `generation_temperature` | Temperature setting for answer generation |

Using separate models allows the system to optimize each stage independently based on its requirements.

## 6. Response Structure

The chatbot returns a structured `ChatbotResponse` containing the results of both processing stages.

The response includes:

- **`rewrite_info`:** Information about the context rewriting process. This field is `None` when processing the first message.
- **`generate_answer_response`:** The prompt sent to the generation model, its generated answer, and token usage.
- **`runtime`:** Total processing time, measured in seconds.
- **`total_tokens`:** Combined token usage from both rewriting and answer generation.

This structure makes it easier to monitor model usage, measure processing performance, and debug individual stages.

## 7. Key Features

- **Context-Aware Conversations:** Incorporates relevant previous conversational information into follow-up requests.
- **Context Rewriting:** Transforms conversational history and the latest message into an updated prompt.
- **Independent LLM Configuration:** Supports separate models, API keys, and generation parameters for rewriting and answer generation.
- **Structured Responses:** Returns detailed information about each processing stage.
- **Token Usage Tracking:** Tracks token consumption across both models.
- **Runtime Monitoring:** Measures the total execution time of each chatbot request.

## 8. Summary

Chatbot-Basic enhances traditional single-stage LLM interactions through a two-stage architecture: Context Rewriting and Answer Generation.

By transforming conversational history into an updated, self-contained prompt, the system enables follow-up questions to be processed with relevant context without repeatedly sending the entire conversation history to the generation model.

This architecture provides a foundation for building more advanced conversational AI systems with improved context management, modularity, and flexibility.

## 9. How to run?
**Step 1**: Open a terminal in the project directory, then create a venv using the command: `python -m venv .venv`.

**Step 2**: Access the virtual environment (venv). On Windows, use the command: `.venv\Scripts\Activate`.

**Step 3**: Install the necessary libraries: `pip install -r requirements.txt`.

**Step 4**: The `.env` configuration is structured as follows:
```
LLM_API_KEY=AQ.Ab8RN6IXwB.............
LLM_MODEL=gemini-3.5-flash-lite
LLM_REWRITE_API_KEY=AQ.Ab8RN6I_oVcBCrAU0S..............
LLM_REWRITE_MODEL=gemini-3.5-flash-lite
```
Please note that we are using Google's services and the Gemini models.

**Step 5**: Run the project using the command: `python main.py`.

**Step 6**: Once complete, you can explore it by visiting the following link: http://localhost:8000/