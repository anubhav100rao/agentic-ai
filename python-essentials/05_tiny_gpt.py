"""Train a tiny character-level language model on a few lines of text."""

import torch
from torch import nn
from torch.nn import functional as F


CONTEXT_SIZE = 16
TEXT = "the cat sat on the mat.\nthe dog sat by the door.\n"


class TinyGPT(nn.Module):
    def __init__(self, vocab_size):
        super().__init__()
        width = 32
        self.token_embedding = nn.Embedding(vocab_size, width)
        self.position_embedding = nn.Embedding(CONTEXT_SIZE, width)
        self.block = nn.TransformerEncoderLayer(
            d_model=width, nhead=2, dim_feedforward=64,
            dropout=0.0, activation="gelu", batch_first=True, norm_first=True,
        )
        self.output = nn.Linear(width, vocab_size)

    def forward(self, tokens):
        length = tokens.size(1)
        positions = torch.arange(length, device=tokens.device)
        hidden = self.token_embedding(tokens) + self.position_embedding(positions)
        # Block attention to future positions so each prediction uses only its prefix.
        mask = torch.ones(length, length, dtype=torch.bool, device=tokens.device).triu(1)
        return self.output(self.block(hidden, src_mask=mask))


def main():
    torch.manual_seed(7)
    torch.set_num_threads(1)

    vocab = sorted(set(TEXT))
    char_to_id = {char: index for index, char in enumerate(vocab)}
    data = torch.tensor([char_to_id[char] for char in TEXT])
    windows = data.unfold(0, CONTEXT_SIZE + 1, 1)

    model = TinyGPT(len(vocab))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)

    for step in range(1, 101):
        batch = windows[torch.randint(len(windows), (8,))]
        inputs, targets = batch[:, :-1], batch[:, 1:]  # Targets are one character ahead.
        logits = model(inputs)
        loss = F.cross_entropy(logits.flatten(0, 1), targets.flatten())

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        if step == 1 or step % 50 == 0:
            print(f"step {step:3d} | loss {loss.item():.3f}")

    model.eval()
    generated = torch.tensor([[char_to_id[char] for char in "the "]])
    with torch.no_grad():
        for _ in range(40):
            logits = model(generated[:, -CONTEXT_SIZE:])
            probabilities = logits[:, -1].softmax(dim=-1)
            next_token = torch.multinomial(probabilities, num_samples=1)
            generated = torch.cat((generated, next_token), dim=1)

    print("\n" + "".join(vocab[token] for token in generated[0].tolist()))


if __name__ == "__main__":
    main()
