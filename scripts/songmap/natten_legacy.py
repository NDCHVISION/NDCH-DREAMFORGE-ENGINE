"""Pure-PyTorch versions of the legacy NATTEN ops allin1 was trained with (natten1dqkrpb, natten1dav,
natten2dqkrpb, natten2dav). Current NATTEN (0.20+) removed them. Semantics follow legacy NATTEN:
each query attends to `kernel_size` keys spaced by `dilation` within its dilation group, the window
shifts (not pads) at the edges, and the relative-position bias index is (k-1) + (j-i)/dilation."""
import torch


def _neighbours(L: int, k: int, d: int, device):
    i = torch.arange(L, device=device)
    g, p = i % d, i // d
    Lg = (L - g + d - 1) // d                       # length of this query's dilation group
    if int(Lg.min()) < k:
        raise ValueError(f'sequence too short: group length {int(Lg.min())} < kernel {k}')
    start = torch.clamp(p - k // 2, min=0)
    start = torch.minimum(start, Lg - k)
    ki = torch.arange(k, device=device)
    j = g[:, None] + (start[:, None] + ki[None, :]) * d            # [L, k] key positions
    b = (k - 1) + (j - i[:, None]) // d                             # [L, k] bias index into 2k-1
    return j, b


def natten1dqkrpb(q, kk, rpb, kernel_size, dilation):
    # q, kk: [B, H, L, D]; rpb: [H, 2k-1] -> [B, H, L, k]
    L = q.shape[2]
    j, b = _neighbours(L, kernel_size, dilation, q.device)
    keys = kk[:, :, j]                                              # [B, H, L, k, D]
    s = (q.unsqueeze(3) * keys).sum(-1)
    return s + rpb[:, b].unsqueeze(0)


def natten1dav(a, v, kernel_size, dilation):
    L = v.shape[2]
    j, _ = _neighbours(L, kernel_size, dilation, v.device)
    return (a.unsqueeze(-1) * v[:, :, j]).sum(3)


def natten2dqkrpb(q, kk, rpb, kernel_size, dilation):
    # q, kk: [B, H, X, Y, D]; rpb: [H, 2k-1, 2k-1] -> [B, H, X, Y, k*k]
    X, Y, k = q.shape[2], q.shape[3], kernel_size
    jx, bx = _neighbours(X, k, dilation, q.device)
    jy, by = _neighbours(Y, k, dilation, q.device)
    keys = kk[:, :, jx][:, :, :, :, jy]                             # [B, H, X, k, Y, k, D]
    keys = keys.permute(0, 1, 2, 4, 3, 5, 6)                        # [B, H, X, Y, k, k, D]
    s = (q[:, :, :, :, None, None, :] * keys).sum(-1)               # [B, H, X, Y, k, k]
    bias = rpb[:, bx[:, None, :, None], by[None, :, None, :]]       # [H, X, Y, k, k]
    return (s + bias.unsqueeze(0)).flatten(-2)


def natten2dav(a, v, kernel_size, dilation):
    X, Y, k = v.shape[2], v.shape[3], kernel_size
    jx, _ = _neighbours(X, k, dilation, v.device)
    jy, _ = _neighbours(Y, k, dilation, v.device)
    vals = v[:, :, jx][:, :, :, :, jy].permute(0, 1, 2, 4, 3, 5, 6)  # [B, H, X, Y, k, k, D]
    a = a.view(*a.shape[:-1], k, k)
    return (a.unsqueeze(-1) * vals).sum((4, 5))


def install():
    import natten.functional as f
    for fn in (natten1dqkrpb, natten1dav, natten2dqkrpb, natten2dav):
        setattr(f, fn.__name__, fn)
