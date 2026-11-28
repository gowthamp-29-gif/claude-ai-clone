
import re
from google.genai import types


# Text model
TEXT_MODEL = "gemini-3.5-flash-lite"

# Image generation model
IMAGE_MODEL = "gemini-3.1-flash-lite-image"


def wants_image_generation(prompt):

    pattern = (
        r"\b(generate|create|draw|make|give(?: me)?|show me)\b"
        r".*\b(image|picture|photo|portrait|illustration|artwork)\b"
    )

    return bool(re.search(pattern, prompt, re.IGNORECASE))


def get_ai_response(client, messages, image=None, pdf_text=None):

    conversation = ""

    for message in messages[-20:]:

        content = message["content"]

        # Remove generated image markers
        content = re.sub(
            r"\[\[GENERATED_IMAGE:.*?\]\]",
            "",
            content
        ).strip()

        if content:
            conversation += (
                f"{message['role']}: {content}\n"
            )

    # Get latest user question
    latest_question = ""

    for message in reversed(messages):

        if message["role"] == "user":
            latest_question = message["content"]
            break

    # IMAGE GENERATION
    if wants_image_generation(latest_question):

        prompt = f"""
        Create one high-quality image based on this request:

        {latest_question}

        Return an actual generated image, not just a description.
        """

        response = client.models.generate_content(
            model=IMAGE_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
                image_config=types.ImageConfig(
                    aspect_ratio="1:1"
                )
            )
        )

        generated_image = None
        image_mime_type = None
        answer = ""

        for part in response.parts or []:

            if part.text:
                answer += part.text

            if part.inline_data:

                generated_image = part.inline_data.data
                image_mime_type = part.inline_data.mime_type

        if generated_image is None:

            raise RuntimeError(
                "The image model did not return an image. "
                "Check whether your API key has access to "
                "the image-generation model."
            )

        if not answer.strip():
            answer = "Here is your generated image!"

        return answer, generated_image, image_mime_type

    # NORMAL TEXT / IMAGE UNDERSTANDING / PDF ANSWERING

    prompt = f"""
    You are a helpful AI assistant called Claude AI Clone.

    Answer clearly and accurately.
    Explain difficult topics in simple language.
    Help with coding, education, writing and general questions.

    Conversation:
    {conversation}
    """

    if pdf_text:

        prompt += f"""

        Use this PDF content when answering the user's question.

        PDF CONTENT:
        {pdf_text[:60000]}
        """

    contents = [prompt]

    if image:

        contents.append(
            types.Part.from_bytes(
                data=image.getvalue(),
                mime_type=image.type
            )
        )

    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=contents
    )

    answer = response.text or "I couldn't generate a response."

    return answer, None, None
