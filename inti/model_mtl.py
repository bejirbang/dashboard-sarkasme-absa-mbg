import torch
from torch import nn
from transformers import AutoConfig, AutoModel


class LayerDrop(nn.Module):
    def __init__(self, layer: nn.Module, p: float):
        super().__init__()
        self.layer = layer
        self.p = p

    def forward(self, hidden_states, *args, **kwargs):
        if self.training and self.p > 0 and torch.rand(1).item() < self.p:
            return hidden_states
        return self.layer(hidden_states, *args, **kwargs)


class ModelMTL(nn.Module):
    def __init__(self, nama: str, jumlah_kelas: dict, dropout: float, bert_dropout: float, layerdrop: float):
        super().__init__()
        config = AutoConfig.from_pretrained(nama, hidden_dropout_prob=bert_dropout, attention_probs_dropout_prob=bert_dropout)
        self.bert = AutoModel.from_pretrained(nama, config=config)
        if layerdrop > 0:
            for i in range(len(self.bert.encoder.layer)):
                self.bert.encoder.layer[i] = LayerDrop(self.bert.encoder.layer[i], layerdrop)
        ukuran = self.bert.config.hidden_size
        self.dropout = nn.Dropout(dropout)
        self.kepala = nn.ModuleDict({k: nn.Linear(ukuran, n) for k, n in jumlah_kelas.items()})

    def forward(self, input_ids, attention_mask):
        keluaran = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        cls = self.dropout(keluaran.last_hidden_state[:, 0])
        return {k: kepala(cls) for k, kepala in self.kepala.items()}
