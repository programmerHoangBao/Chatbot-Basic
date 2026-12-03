from model.chatbot import Chatbot
from config import Config

def main():
    config = Config()   
    chatbot = Chatbot(llm_api_key=config.llm_api_key, llm_model=config.llm_model)
    previous_interaction_id = None
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Exiting the chatbot. Goodbye!")
            break
        try:
            response = chatbot.generate_answer(
                input_text=user_input,
                max_output_tokens=config.max_output_token,
                temperature=config.temperature,
                previous_interaction_id=previous_interaction_id
            )
            previous_interaction_id = response.interaction_id
            print(f"Chatbot: {response.output_text}")
        except Exception as e:
            print(f"An error occurred while generating the response. Please try again: {e}")

if __name__ == "__main__":
    main()