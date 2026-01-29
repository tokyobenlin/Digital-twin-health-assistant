
import os
import sys
import json
import numpy as np
import tensorflow as tf
from typing import List, Tuple


SPECIAL_TOKENS = ["<PAD>", "<SOS>", "<EOS>", "<UNK>"]
ALPHABET = [chr(i) for i in range(97, 123)]  
VOCAB = SPECIAL_TOKENS + ALPHABET
CHAR2IDX = {c: i for i, c in enumerate(VOCAB)}
IDX2CHAR = {i: c for c, i in CHAR2IDX.items()}  

PAD_ID = CHAR2IDX["<PAD>"]
SOS_ID = CHAR2IDX["<SOS>"]
EOS_ID = CHAR2IDX["<EOS>"]
UNK_ID = CHAR2IDX["<UNK>"]

VOCAB_SIZE = len(VOCAB)
MAX_LEN = 32      
EMBEDDING_DIM = 64
HIDDEN_UNITS = 128
BATCH_SIZE = 16
CHECKPOINT_PATH = "chatbot_checkpoint"
AUTOTUNE = tf.data.AUTOTUNE


def tokenize_text(text: str, max_len: int = MAX_LEN) -> List[int]:
    
    text = text.lower()
    tokens = [CHAR2IDX.get(c, UNK_ID) for c in text if len(tokens := []) is None]  
   
    tokens = [CHAR2IDX.get(c, UNK_ID) for c in text[:max_len]]
    tokens = [SOS_ID] + tokens + [EOS_ID]
    pad_len = max_len + 2 - len(tokens)
    if pad_len > 0:
        tokens += [PAD_ID] * pad_len
    return tokens[: max_len + 2]


def detokenize(tokens: List[int]) -> str:

    
    chars = []
    for t in tokens:
        if t in {PAD_ID, SOS_ID, EOS_ID}:
            continue
        chars.append(IDX2CHAR.get(t, "?"))
    return "".join(chars).strip()



PROMPTS = ["hello", "hi", "who are you", "what is your name", "bye", "goodbye"]
REPLIES = ["hi", "hello", "i am a chatbot", "i am bot", "see you", "bye"]
DATA_RAW = list(zip(PROMPTS, REPLIES))



class BahdanauAttention(tf.keras.layers.Layer):
    def __init__(self, units):
        super().__init__()
        self.W1 = tf.keras.layers.Dense(units)
        self.W2 = tf.keras.layers.Dense(units)
        self.V = tf.keras.layers.Dense(1)

    def call(self, query, values):
      
        query_with_time_axis = tf.expand_dims(query, 1) 
        score = self.V(tf.nn.tanh(self.W1(query_with_time_axis) + self.W2(values)))
        attention_weights = tf.nn.softmax(score, axis=1)  
        context_vector = attention_weights * values  
        context_vector = tf.reduce_sum(context_vector, axis=1) 
        return context_vector, attention_weights



class Seq2Seq(tf.keras.Model):
    def __init__(self, vocab_size, embed_dim, hidden_units):
        super().__init__()
        self.embedding = tf.keras.layers.Embedding(vocab_size, embed_dim, mask_zero=True)
        self.encoder = tf.keras.layers.GRU(hidden_units, return_sequences=True, return_state=True)
        self.decoder_cell = tf.keras.layers.GRUCell(hidden_units)
        self.attention = BahdanauAttention(hidden_units)
        self.concat = tf.keras.layers.Concatenate(axis=-1)
        self.output_dense = tf.keras.layers.Dense(vocab_size)

    def call(self, enc_input, dec_input, training=False):
        
        enc_embed = self.embedding(enc_input)
        enc_output, enc_state = self.encoder(enc_embed, training=training)  
      
        dec_embed = self.embedding(dec_input)
        dec_state = enc_state
        outputs = []
        for t in range(tf.shape(dec_input)[1]):
            x_t = dec_embed[:, t, :] 
            context_vector, _ = self.attention(dec_state, enc_output) 
            concat_input = self.concat([tf.expand_dims(context_vector, 1), tf.expand_dims(x_t, 1)])
           
            concat_input = tf.squeeze(concat_input, axis=1)
            output, dec_state = self.decoder_cell(concat_input, [dec_state], training=training)
            logits = self.output_dense(output) 
            outputs.append(tf.expand_dims(logits, 1))
        dec_output = tf.concat(outputs, axis=1)  
        return dec_output


# ===== Model / Optimizer / Loss / Checkpoint =====
model = Seq2Seq(VOCAB_SIZE, EMBEDDING_DIM, HIDDEN_UNITS)
loss_fn = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True, reduction='none')
optimizer = tf.keras.optimizers.Adam()

ckpt = tf.train.Checkpoint(step=tf.Variable(1), optimizer=optimizer, model=model)
ckpt_manager = tf.train.CheckpointManager(ckpt, CHECKPOINT_PATH, max_to_keep=5)
if ckpt_manager.latest_checkpoint:
    ckpt.restore(ckpt_manager.latest_checkpoint)
    print(f"🔄 Restored model from {ckpt_manager.latest_checkpoint}")



def prepare_example(pair: Tuple[List[int], List[int]]):
    enc, dec = pair
   
    enc = tf.convert_to_tensor(enc, dtype=tf.int32)
    dec_input = tf.convert_to_tensor([SOS_ID] + dec[1:-1], dtype=tf.int32)  
    dec_target = tf.convert_to_tensor(dec, dtype=tf.int32)
    return enc, dec_input, dec_target


def create_dataset(pairs: List[Tuple[List[int], List[int]]], batch_size=BATCH_SIZE):
    encs = [p[0] for p in pairs]
    dec_targets = [p[1] for p in pairs]
    dec_inputs = [[SOS_ID] + t[1:-1] + [PAD_ID] for t in dec_targets]  #
    enc_tensor = tf.constant(encs, dtype=tf.int32)
    dec_in_tensor = tf.constant(dec_inputs, dtype=tf.int32)
    dec_t_tensor = tf.constant(dec_targets, dtype=tf.int32)
    dataset = tf.data.Dataset.from_tensor_slices((enc_tensor, dec_in_tensor, dec_t_tensor))
    dataset = dataset.shuffle(len(pairs) if len(pairs) > 1 else 1).batch(batch_size).prefetch(AUTOTUNE)
    return dataset



@tf.function
def train_step(enc_input, dec_input, dec_target):
    with tf.GradientTape() as tape:
        logits = model(enc_input, dec_input, training=True)
        mask = tf.cast(tf.not_equal(dec_target, PAD_ID), dtype=tf.float32)
        loss_per_time = loss_fn(dec_target, logits)
        loss = tf.reduce_sum(loss_per_time * mask) / tf.reduce_sum(mask)
    grads = tape.gradient(loss, model.trainable_variables)
    optimizer.apply_gradients(zip(grads, model.trainable_variables))
    ckpt.step.assign_add(1)
    return loss


def train(data_pairs, epochs=30, batch_size=BATCH_SIZE):
    dataset = create_dataset(data_pairs, batch_size)
    print("🧠 Training started")
    for epoch in range(1, epochs + 1):
        total_loss = 0.0
        steps = 0
        for enc_input, dec_input, dec_target in dataset:
            loss = train_step(enc_input, dec_input, dec_target)
            total_loss += loss.numpy()
            steps += 1
        avg_loss = total_loss / steps if steps else 0.0
        if epoch % 5 == 0 or epoch == 1:
            print(f"Epoch {epoch}/{epochs} — Loss: {avg_loss:.4f}")
            ckpt_manager.save()
    print("✅ Training complete & checkpoint saved.")



def beam_search(prompt: str, beam_width: int = 3, max_steps: int = MAX_LEN):
    tokens = tokenize_text(prompt)
    enc_input = tf.constant([tokens], dtype=tf.int32)  
    enc_embed = model.embedding(enc_input)
    enc_output, enc_state = model.encoder(enc_embed)
   
    sequences = [([SOS_ID], SOS_ID, enc_state, 0.0)]

    completed = []

    for _ in range(max_steps):
        all_candidates = []
        for seq, last_token, state, score in sequences:
            dec_input = tf.constant([[last_token]], dtype=tf.int32)
            dec_embed = model.embedding(dec_input)
            context_vector, _ = model.attention(state, enc_output)
            x = tf.concat([tf.expand_dims(context_vector, 1), tf.expand_dims(dec_embed[:, 0, :], 1)], axis=-1)
            x = tf.squeeze(x, axis=1)
            output, new_state = model.decoder_cell(x, [state])
            logits = model.output_dense(output)  
            log_probs = tf.nn.log_softmax(logits)[0].numpy()  

            top_k_idx = np.argsort(-log_probs)[:beam_width]
            for idx in top_k_idx:
                new_score = score + float(log_probs[idx])
                candidate_tokens = seq + [int(idx)]
                if idx == EOS_ID:
                    completed.append((candidate_tokens, new_state, new_score))
                else:
                    all_candidates.append((candidate_tokens, int(idx), new_state, new_score))

       
        sequences = sorted(all_candidates, key=lambda x: x[3], reverse=True)[:beam_width]
        if not sequences:
            break
    if completed:
        best = max(completed, key=lambda x: x[2])
        return detokenize(best[0])

    if sequences:
        best_partial = max(sequences, key=lambda x: x[3])
        return detokenize(best_partial[0])

    return ""



def chat(prompt: str, beam_width: int = 3):
    prompt = prompt.lower()[:MAX_LEN]
    return beam_search(prompt, beam_width=beam_width)



def continual_learning(prompt: str, user_feedback: int = 1):
   
    reply = chat(prompt)
    print(f"🤖 Bot: {reply}")
    if user_feedback > 0:
        print("👍 Positive feedback: reinforcing by training on recent example.")
        DATA_APPEND = (tokenize_text(prompt), tokenize_text(reply))
        # Train on recent single example (small epochs)
        train([DATA_APPEND], epochs=3, batch_size=1)
    else:
        print("👎 Negative feedback: no training performed.")
    return reply


def build_pairs_from_raw(raw_pairs: List[Tuple[str, str]]):
    pairs = []
    for p, r in raw_pairs:
        enc = tokenize_text(p)
        dec = tokenize_text(r)
        pairs.append((enc, dec))
    return pairs



def _interactive_chat():
    print("Interactive chat (type 'quit' to exit).")
    while True:
        try:
            user = input("You: ").strip()
        except KeyboardInterrupt:
            print("\nExiting.")
            break
        if not user or user.lower() in ("quit", "exit"):
            break
        resp = chat(user, beam_width=3)
        print("Bot:", resp)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Train or chat with the seq2seq chatbot.")
    parser.add_argument("mode", choices=["train", "chat", "test"], help="Mode to run")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--beam", type=int, default=3)
    args = parser.parse_args()

    pairs = build_pairs_from_raw(DATA_RAW)

    if args.mode == "train":
        train(pairs, epochs=args.epochs, batch_size=BATCH_SIZE)
    elif args.mode == "chat":
        _interactive_chat()
    elif args.mode == "test":
        for p, _ in DATA_RAW:
            print("Q:", p, "->", "A:", chat(p, beam_width=args.beam))
