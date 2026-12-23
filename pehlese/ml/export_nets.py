"""Copies the trained PyTorch weights into .npz files for nets.py. Run after train_names.py or train_ring.py."""
import pathlib
import numpy as np, torch
A = pathlib.Path(__file__).resolve().parent / 'artifacts'
for k in ('names', 'ring'):
    np.savez_compressed(A / f'{k}.npz', **{n: v.numpy() for n, v in torch.load(A / f'{k}.pt', weights_only=True).items() if v.is_floating_point()})
