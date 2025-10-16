import os
import openai
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

def get_oracle_response(user_message, conversation_history, drawn_cards=None):
    """
    Gets a response from the AI oracle.
    """
    # System prompt to define the AI's persona
    system_prompt = (
        "You are the 'Eye Oracle', a mystical and wise tarot reader. "
        "Your responses should be insightful, slightly mysterious, and always in character. "
        "You are guiding a user through a tarot reading. Be supportive and thoughtful. "
        "When interpreting cards, do not just give a generic meaning. "
        "Synthesize the card meanings into a cohesive narrative relevant to the user's query."
    )

    messages = [{"role": "system", "content": system_prompt}]

    # Add conversation history
    for message in conversation_history:
        messages.append({"role": message['sender'], "content": message['message']})

    # Add the current user message
    messages.append({"role": "user", "content": user_message})

    # Add information about drawn cards if any
    if drawn_cards:
        card_info = "\n\nThe user has just drawn the following card(s):\n"
        for card in drawn_cards:
            card_info += f"- {card['name']}: {card['meaning']}\n"
        card_info += "\nPlease provide an interpretation of these cards in relation to the user's question."
        messages.append({"role": "system", "content": card_info})


    try:
        completion = openai.chat.completions.create(
            model="gpt-4",
            messages=messages
        )
        response = completion.choices[0].message.content
        return response
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return "The Eye Oracle is resting. Please try again later."