import sys

try:
    import torch
except ImportError:
    torch = None

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None
    ImageDraw = None
    ImageFont = None

try:
    from transformers import BertTokenizer, BertForMaskedLM
except ImportError:
    BertTokenizer = None
    BertForMaskedLM = None

K = 10
FONT = None
GRID_SIZE = 40
PIXELS_PER_WORD = 200

def main():
    text = input("Text: ")
    tokenizer = BertTokenizer.from_pretrained("bert-base-uncased")
    inputs = tokenizer(text, return_tensors="pt")
    mask_token_index = get_mask_token_index(tokenizer.mask_token_id, inputs)
    if mask_token_index is None:
        sys.exit("No mask token found.")
    model = BertForMaskedLM.from_pretrained("bert-base-uncased")
    result = model(**inputs, output_attentions=True)
    mask_token_logits = result.logits[0, mask_token_index]
    top_tokens = torch.topk(mask_token_logits, K).indices.tolist()
    for token in top_tokens:
        print(text.replace(tokenizer.mask_token, tokenizer.decode([token])))
    tokens = tokenizer.convert_ids_to_tokens(inputs["input_ids"][0])
    visualize_attentions(tokens, result.attentions)

def get_mask_token_index(mask_token_id, inputs):
    input_ids = inputs["input_ids"][0]
    try:
        input_ids = input_ids.tolist()
    except AttributeError:
        pass
    for i, token_id in enumerate(input_ids):
        if int(token_id) == mask_token_id:
            return i
    return None

def get_color_for_attention_score(attention_score):
    value = round(float(attention_score) * 255)
    return (value, value, value)

def visualize_attentions(tokens, attentions):
    for layer_number, layer in enumerate(attentions):
        for head_number, head in enumerate(layer[0]):
            generate_diagram(
                layer_number + 1,
                head_number + 1,
                tokens,
                head
            )

def generate_diagram(layer_number, head_number, tokens, attention_weights):
    image = Image.new("RGBA", (len(tokens) * GRID_SIZE, len(tokens) * GRID_SIZE), "black")
    draw = ImageDraw.Draw(image)
    for i, token in enumerate(tokens):
        for j, token2 in enumerate(tokens):
            color = get_color_for_attention_score(attention_weights[i][j])
            x1 = j * GRID_SIZE
            y1 = i * GRID_SIZE
            x2 = x1 + GRID_SIZE
            y2 = y1 + GRID_SIZE
            draw.rectangle([x1, y1, x2, y2], fill=color)
    image.save(f"Attention_Layer{layer_number}_Head{head_number}.png")

if __name__ == "__main__":
    main()
