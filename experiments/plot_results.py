"""Vẽ đồ thị và xuất bảng số liệu từ các file CSV trong experiments/results/.

Chạy sau run_experiments.py (từ thư mục gốc của dự án):
    python experiments/plot_results.py

Đầu ra:
    experiments/results/figures/*.png      các đồ thị cho báo cáo
    experiments/results/summary_tables.md  các bảng số liệu (dạng Markdown) để dán vào báo cáo

Thí nghiệm nào chưa có file CSV thì được bỏ qua.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FIG = os.path.join(RES, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.grid": True,
                     "grid.alpha": 0.3, "figure.dpi": 130})
C_COLORS = {0.5: "#1f77b4", 1.0: "#2ca02c", 1.4: "#ff7f0e", 2.0: "#d62728"}
C_MARK = {0.5: "o", 1.0: "s", 1.4: "^", 2.0: "D"}
POLICY_COLORS = {"random": "#1f77b4", "heuristic": "#d62728"}


def wilson(k, n, z=1.96):
    """Khoảng tin cậy Wilson 95% cho tỷ lệ k/n."""
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


def errbars(df, col):
    """Thanh sai số (dưới, trên) tính theo tỷ lệ 0-1, dùng cho cột `col` (win/draw/loss)."""
    lo, hi = [], []
    for _, r in df.iterrows():
        a, b = wilson(r[col], r["games"])
        lo.append(max(0.0, r[col + "_rate"] - a))
        hi.append(max(0.0, b - r[col + "_rate"]))
    return np.array([lo, hi])


def save(name):
    path = os.path.join(FIG, name)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
    print("  ->", path)


def clabel(c):
    return f"c = {c}" + (" (≈√2)" if abs(float(c) - 1.4) < 1e-9 else "")


def read(name):
    p = os.path.join(RES, name)
    return pd.read_csv(p) if os.path.exists(p) else None


def line_with_ci(ax, g, col, label, color, marker="o"):
    g = g.sort_values("iterations")
    ax.errorbar(g.iterations, g[col + "_rate"] * 100, yerr=errbars(g, col) * 100, marker=marker,
                color=color, label=label, capsize=3, lw=1.8)


# --------------------------------------------------------------------------
def plot_A():
    df = read("A_minimax_vs_alphabeta.csv")
    if df is None:
        return
    df = df.copy()
    df["label"] = df["position"] + "\nđộ sâu " + df["depth"].astype(str)
    order = [m for m in ("Minimax", "Alpha-Beta", "Alpha-Beta + sắp xếp nước") if m in set(df["method"])]
    piv = df.pivot_table(index="label", columns="method", values="nodes", sort=False)[order]
    colors = {"Minimax": "#9467bd", "Alpha-Beta": "#2ca02c", "Alpha-Beta + sắp xếp nước": "#ff7f0e"}
    ax = piv.plot(kind="bar", figsize=(12, 5.2), color=[colors[m] for m in order], width=0.8)
    ax.set_yscale("log")
    ax.set_ylabel("Số nút duyệt (thang log)")
    ax.set_xlabel("")
    ax.set_title("Số nút duyệt: Minimax, Alpha-Beta và Alpha-Beta có sắp xếp nước đi")
    plt.xticks(rotation=60, ha="right", fontsize=8)
    ax.legend(title="")
    save("A_nodes_minimax_vs_alphabeta.png")

    # thời gian chạy
    piv = df.pivot_table(index="label", columns="method", values="time_sec", sort=False)[order]
    ax = piv.plot(kind="bar", figsize=(12, 5.2), color=[colors[m] for m in order], width=0.8)
    ax.set_yscale("log")
    ax.set_ylabel("Thời gian (giây, thang log)")
    ax.set_xlabel("")
    ax.set_title("Thời gian chạy: Minimax, Alpha-Beta và Alpha-Beta có sắp xếp nước đi")
    plt.xticks(rotation=60, ha="right", fontsize=8)
    ax.legend(title="")
    save("A2_time_minimax_vs_alphabeta.png")


def plot_B():
    df = read("B_mcts_c_iterations.csv")
    if df is None:
        return
    # Hình 1 (yêu cầu của đề): iteration - tỷ lệ thắng, 4 giá trị c, đối thủ random
    d = df[df.opponent == "random"]
    plt.figure(figsize=(7.5, 5))
    ax = plt.gca()
    for c, g in d.groupby("c"):
        line_with_ci(ax, g, "win", clabel(c), C_COLORS[c], C_MARK[c])
    ax.set_xscale("log")
    ax.set_xlabel("Số iteration của MCTS (thang log)")
    ax.set_ylabel("Tỷ lệ thắng (%)")
    ax.set_title("MCTS (rollout random) vs Random, 3x3\nẢnh hưởng của c (có khoảng tin cậy 95%)")
    ax.legend()
    save("B1_winrate_vs_random.png")

    # Hình 2: đối thủ hoàn hảo, tỷ lệ THUA (kiểm chứng "không bao giờ thua")
    d = df[df.opponent == "perfect"]
    plt.figure(figsize=(7.5, 5))
    ax = plt.gca()
    for c, g in d.groupby("c"):
        line_with_ci(ax, g, "loss", clabel(c), C_COLORS[c], C_MARK[c])
    ax.set_xscale("log")
    ax.set_xlabel("Số iteration của MCTS (thang log)")
    ax.set_ylabel("Tỷ lệ thua (%)")
    ax.set_title("MCTS (rollout random) vs đối thủ hoàn hảo, 3x3\nTỷ lệ thua giảm về 0 khi tăng iteration")
    ax.legend()
    save("B2_lossrate_vs_perfect.png")

    # Hình 3: tỷ lệ không thua (thắng + hòa)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    for ax, (opp, title) in zip(axes, (("random", "vs Random"), ("perfect", "vs hoàn hảo"))):
        d = df[df.opponent == opp].copy()
        d["notlose"] = d.win_rate + d.draw_rate
        for c, g in d.groupby("c"):
            g = g.sort_values("iterations")
            ax.plot(g.iterations, g.notlose * 100, marker=C_MARK[c], color=C_COLORS[c], label=clabel(c))
        ax.set_xscale("log")
        ax.set_xlabel("Số iteration (thang log)")
        ax.set_title(f"Tỷ lệ không thua {title}")
    axes[0].set_ylabel("Thắng + Hòa (%)")
    axes[0].legend()
    save("B3_notlose.png")

    # Hình 4: so sánh 4 giá trị c tại vài mức iteration (đối thủ hoàn hảo)
    d = df[(df.opponent == "perfect") & (df.iterations.isin([50, 100, 200]))]
    if not d.empty:
        fig, ax = plt.subplots(figsize=(7.5, 5))
        its = sorted(d.iterations.unique())
        cs = sorted(d.c.unique())
        width = 0.8 / len(cs)
        for j, c in enumerate(cs):
            vals = [d[(d.iterations == it) & (d.c == c)].loss_rate.iloc[0] * 100 for it in its]
            ax.bar(np.arange(len(its)) + j * width, vals, width, color=C_COLORS[c], label=clabel(c))
        ax.set_xticks(np.arange(len(its)) + width * (len(cs) - 1) / 2)
        ax.set_xticklabels([f"{it} iteration" for it in its])
        ax.set_ylabel("Tỷ lệ thua vs hoàn hảo (%)")
        ax.set_title("So sánh các giá trị c ở số iteration trung bình")
        ax.legend()
        save("B4_c_comparison.png")


def plot_C():
    df = read("C_rollout_compare.csv")
    if df is None:
        return
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    for pol, g in df[df.opponent == "random"].groupby("policy"):
        line_with_ci(axes[0], g, "win", f"rollout {pol}", POLICY_COLORS[pol])
    axes[0].set_title("Tỷ lệ thắng vs Random")
    axes[0].set_ylabel("%")
    for pol, g in df[df.opponent == "perfect"].groupby("policy"):
        line_with_ci(axes[1], g, "loss", f"rollout {pol}", POLICY_COLORS[pol])
    axes[1].set_title("Tỷ lệ thua vs đối thủ hoàn hảo")
    for ax in axes[:2]:
        ax.set_xscale("log")
        ax.set_xlabel("Số iteration (thang log)")
        ax.legend()
    for pol, g in df[df.opponent == "perfect"].groupby("policy"):
        g = g.sort_values("iterations")
        axes[2].plot(g.iterations, g.sec_per_game * 1000, marker="o", color=POLICY_COLORS[pol], label=f"rollout {pol}")
    axes[2].set_xscale("log")
    axes[2].set_yscale("log")
    axes[2].set_xlabel("Số iteration (thang log)")
    axes[2].set_ylabel("ms / ván")
    axes[2].set_title("Chi phí thời gian")
    axes[2].legend()
    save("C_rollout_random_vs_heuristic.png")

    plt.figure(figsize=(7.5, 5))
    for pol, g in df[df.opponent == "perfect"].groupby("policy"):
        g = g.sort_values("sec_per_game")
        plt.plot(g.sec_per_game * 1000, g.loss_rate * 100, marker="o", color=POLICY_COLORS[pol], label=f"rollout {pol}")
    plt.xscale("log")
    plt.xlabel("Thời gian mỗi ván (ms, thang log)")
    plt.ylabel("Tỷ lệ thua vs hoàn hảo (%)")
    plt.title("So sánh ở cùng ngân sách thời gian")
    plt.legend()
    save("C2_rollout_equal_time.png")


def plot_D():
    df = read("D_select_N_vs_WN.csv")
    if df is None:
        return
    plt.figure(figsize=(7.5, 5))
    ax = plt.gca()
    for (sel, g), col in zip(df.groupby("select"), ("#d62728", "#1f77b4")):
        line_with_ci(ax, g, "loss", sel, col)
    ax.set_xscale("log")
    ax.set_xlabel("Số iteration (thang log)")
    ax.set_ylabel("Tỷ lệ thua vs hoàn hảo (%)")
    ax.set_title("Chọn nước theo N lớn nhất và theo W/N lớn nhất")
    ax.legend()
    save("D_select_N_vs_WN.png")


def plot_E():
    df = read("E_root_stats_detail.csv")
    if df is None:
        return
    it = sorted(df.iterations.unique())[0]  # số iteration nhỏ nhất: chênh lệch N và W/N rõ nhất
    g = df[df.iterations == it].sort_values("N", ascending=False)
    fig, ax1 = plt.subplots(figsize=(8, 4.8))
    x = list(range(len(g)))
    ax1.bar(x, g.N, color="#1f77b4", alpha=0.8, label="N (số lượt thăm)")
    ax1.set_ylabel("N")
    ax1.set_xticks(x)
    ax1.set_xticklabels(g.move)
    ax1.set_xlabel("Nước đi (hàng,cột)")
    ax2 = ax1.twinx()
    ax2.plot(x, g.W_over_N, "o-", color="#d62728", label="W/N")
    ax2.set_ylabel("W/N")
    ax2.set_ylim(0, 1.05)
    ax2.grid(False)
    ax1.set_title(f"Các nút con của gốc sau {it} iteration (một lần chạy)")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper right")
    save("E_root_children_N_vs_WN.png")

    s = read("E_root_stats_summary.csv")
    if s is not None:
        fig, ax = plt.subplots(figsize=(7.5, 4.8))
        ax.plot(s.iterations, s.pct_two_rules_differ, "o-", color="#9467bd", label="Hai tiêu chí chọn khác nhau (%)")
        ax.set_xlabel("Số iteration")
        ax.set_ylabel("% số lần chạy")
        ax2 = ax.twinx()
        ax2.plot(s.iterations, s.avg_N_of_WN_pick, "s--", color="#d62728", label="N trung bình của nước chọn theo W/N")
        ax2.set_ylabel("N trung bình")
        ax2.grid(False)
        h1, l1 = ax.get_legend_handles_labels()
        h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.17))
        ax.set_title("N và W/N hội tụ về cùng một nước khi tăng iteration")
        save("E2_rules_converge.png")


def plot_F():
    df = read("F_large_board.csv")
    if df is None:
        return
    ax = df.set_index("policy")[["win", "draw", "loss"]].plot(kind="bar", stacked=True, figsize=(6, 4.5),
                                                              color=["#2ca02c", "#aaaaaa", "#d62728"])
    ax.set_ylabel("Số ván")
    r = df.iloc[0]
    ax.set_title(f"Bàn {r.board}: MCTS {int(r.iterations)} iteration vs Minimax độ sâu {int(r.minimax_depth)}")
    ax.legend(["Thắng", "Hòa", "Thua"])
    plt.xticks(rotation=0)
    save("F_large_board.png")


def plot_G():
    df = read("G_heuristic_vs_random_rollout.csv")
    if df is None:
        return
    fig, axes = plt.subplots(1, len(df), figsize=(5 * len(df), 4.5), squeeze=False)
    for ax, (_, r) in zip(axes[0], df.iterrows()):
        ax.bar(["Heuristic\nthắng", "Hòa", "Heuristic\nthua"], [r.win, r.draw, r.loss],
               color=["#2ca02c", "#aaaaaa", "#d62728"])
        ax.set_ylabel("Số ván")
        ax.set_title(f"Heuristic {int(r.heuristic_iterations)} it vs Random {int(r.random_iterations)} it\n"
                     f"{r.board}, {int(r.games)} ván")
    save("G_heuristic_vs_random_rollout.png")


def plot_H():
    h1 = read("H1_never_lose_games.csv")
    h2 = read("H2_never_lose_exhaustive.csv")
    if h2 is not None:
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        for tactics, marker, ls in ((False, "o", "-"), (True, "s", "--")):
            d = h2[h2.tactics == tactics]
            for side, col in (("X (đi trước)", "#1f77b4"), ("O (đi sau)", "#d62728")):
                g = d[d.side == side].sort_values("iterations")
                if g.empty:
                    continue
                axes[0].plot(g.iterations, g.loss_rate * 100, marker=marker, ls=ls, color=col,
                             label=f"{side}{' + tactics' if tactics else ''}")
                axes[1].plot(g.iterations, g.repeats_with_loss / g.repeats * 100, marker=marker, ls=ls, color=col,
                             label=f"{side}{' + tactics' if tactics else ''}")
        axes[0].set_ylabel("% chiến lược của đối thủ đánh bại được MCTS")
        axes[0].set_title("Duyệt vét cạn: tỷ lệ chiến lược đối thủ thắng")
        axes[1].set_ylabel("% lần lặp (một lần lấy mẫu MCTS) có ít nhất 1 ván thua")
        axes[1].set_title("Độ tin cậy 'không thua' của MCTS")
        from matplotlib.ticker import NullFormatter
        for ax in axes:
            ax.set_xscale("log")
            ax.xaxis.set_minor_formatter(NullFormatter())
            ax.set_xlabel("Số iteration (thang log)")
            ax.legend(fontsize=8)
        save("H2_never_lose_exhaustive.png")
    if h1 is not None:
        fig, ax = plt.subplots(figsize=(7.5, 4.8))
        d = h1[h1.opponent == "perfect"].sort_values("iterations")
        x = np.arange(len(d))
        ax.bar(x - 0.2, d.draw, 0.4, color="#aaaaaa", label="Hòa")
        ax.bar(x + 0.2, d.loss, 0.4, color="#d62728", label="Thua")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{int(i)} it\n({int(n)} ván)" for i, n in zip(d.iterations, d.games)])
        ax.set_ylabel("Số ván")
        ax.set_title("MCTS vs đối thủ hoàn hảo, 3x3: số ván thua")
        ax.legend()
        save("H1_never_lose_games.png")


def plot_I():
    df = read("I_five_in_row.csv")
    if df is None:
        return
    d = df[df.experiment != "I1"].copy()
    if not d.empty:
        d["lab"] = d.experiment + " " + d.player.str.replace("MCTS ", "", regex=False)
        ax = d.set_index("lab")[["win", "draw", "loss"]].plot(kind="barh", stacked=True, figsize=(9, 5),
                                                              color=["#2ca02c", "#aaaaaa", "#d62728"])
        ax.set_xlabel("Số ván")
        ax.set_ylabel("")
        ax.set_title(f"Luật 5 quân ({d.board.iloc[0]}): MCTS đấu Minimax độ sâu 2")
        ax.legend(["Thắng", "Hòa", "Thua"])
        save("I_five_in_row_vs_minimax.png")
    d = df[df.experiment == "I1"]
    if not d.empty:
        r = d.iloc[0]
        plt.figure(figsize=(5.5, 4.2))
        plt.bar(["Heuristic\nthắng", "Hòa", "Heuristic\nthua"], [r.win, r.draw, r.loss],
                color=["#2ca02c", "#aaaaaa", "#d62728"])
        plt.ylabel("Số ván")
        plt.title(f"{r.board}: rollout heuristic vs random\n({r.budget}, {int(r.games)} ván)")
        save("I1_heuristic_vs_random_five.png")


# --------------------------------------------------------------------------
def md_table(df, floatfmt=None):
    """Bảng Markdown từ DataFrame (không cần thư viện tabulate)."""
    cols = [str(df.index.name or "")] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for idx, row in df.astype(object).iterrows():  # astype(object): giữ nguyên số nguyên, không ép thành số thực
        cells = [str(idx)]
        for v in row:
            cells.append(floatfmt.format(v) if floatfmt and isinstance(v, (float, np.floating)) else (str(int(v)) if isinstance(v, (float, np.floating)) and float(v).is_integer() else str(v)))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def make_tables():
    """Xuất các bảng số liệu chính ra summary_tables.md để dán vào báo cáo."""
    out = ["# Bảng số liệu thực nghiệm (tự sinh bởi plot_results.py)\n"]

    a = read("A_minimax_vs_alphabeta.csv")
    if a is not None:
        pos_order = list(a.position.unique())
        p = a.pivot_table(index=["position", "depth"], columns="method", values="nodes", aggfunc="first")
        p = p.sort_index(key=lambda idx: idx.map(pos_order.index) if idx.name == "position" else idx)
        p = p[[m for m in ("Minimax", "Alpha-Beta", "Alpha-Beta + sắp xếp nước") if m in p.columns]].copy()
        p["Giảm (Alpha-Beta)"] = (p["Minimax"] / p["Alpha-Beta"]).round(1)
        if "Alpha-Beta + sắp xếp nước" in p.columns:
            p["Giảm (có sắp xếp)"] = (p["Minimax"] / p["Alpha-Beta + sắp xếp nước"]).round(1)
        for col in [m for m in ("Minimax", "Alpha-Beta", "Alpha-Beta + sắp xếp nước") if m in p.columns]:
            p[col] = p[col].astype(int)
        p.index = [f"{a_} / độ sâu {b}" for a_, b in p.index]
        out += ["## A. Số nút duyệt\n", md_table(p), ""]

    b = read("B_mcts_c_iterations.csv")
    if b is not None:
        for opp, col, title in (("random", "win_rate", "tỷ lệ thắng (%) vs Random"),
                                ("perfect", "loss_rate", "tỷ lệ thua (%) vs đối thủ hoàn hảo")):
            p = (b[b.opponent == opp].pivot(index="iterations", columns="c", values=col) * 100).round(1)
            p.columns = [f"c = {c}" for c in p.columns]
            out += [f"## B. MCTS, {title}\n", md_table(p), ""]
        n = int(b.games.iloc[0])
        out.append(f"(mỗi ô: {n} ván, đổi lượt đi trước)\n")

    c_ = read("C_rollout_compare.csv")
    if c_ is not None:
        for opp, col, title in (("random", "win_rate", "tỷ lệ thắng (%) vs Random"),
                                ("perfect", "loss_rate", "tỷ lệ thua (%) vs đối thủ hoàn hảo")):
            p = (c_[c_.opponent == opp].pivot(index="iterations", columns="policy", values=col) * 100).round(1)
            p.columns = [f"rollout {c}" for c in p.columns]
            out += [f"## C. Rollout, {title}\n", md_table(p), ""]
        p = c_[c_.opponent == "perfect"].pivot(index="iterations", columns="policy", values="sec_per_game")
        p = (p * 1000).round(1)
        p.columns = [f"rollout {c} (ms/ván)" for c in p.columns]
        out += ["## C. Thời gian mỗi ván\n", md_table(p), ""]

    d = read("D_select_N_vs_WN.csv")
    if d is not None:
        p = (d.pivot(index="iterations", columns="select", values="loss_rate") * 100).round(1)
        out += ["## D. Tỷ lệ thua (%) vs đối thủ hoàn hảo: chọn theo N và theo W/N\n", md_table(p), ""]

    e = read("E_root_stats_summary.csv")
    if e is not None:
        out += ["## E. Tại thế cờ thử nghiệm (nước đúng duy nhất là chặn ô 0,1)\n",
                md_table(e.set_index("iterations")), ""]

    f = read("F_large_board.csv")
    if f is not None:
        out += ["## F. Bàn lớn: MCTS vs Minimax\n", md_table(f.set_index("policy")[["win", "draw", "loss", "sec_per_game"]]), ""]
    g = read("G_heuristic_vs_random_rollout.csv")
    if g is not None:
        out += ["## G. Heuristic rollout vs random rollout (bàn lớn)\n",
                md_table(g.set_index("random_iterations")[["heuristic_iterations", "win", "draw", "loss", "sec_per_game"]]), ""]

    h1 = read("H1_never_lose_games.csv")
    if h1 is not None:
        t = h1.set_index(["opponent", "iterations"])[["games", "win", "draw", "loss"]]
        t.index = [f"{o} / {i} it" for o, i in t.index]
        out += ["## H1. Kiểm chứng 'không thua' bằng nhiều ván (3x3)\n", md_table(t), ""]
    h2 = read("H2_never_lose_exhaustive.csv")
    if h2 is not None:
        t = h2.copy()
        t["cấu hình"] = t.iterations.astype(str) + " it" + t.tactics.map({True: " + tactics", False: ""})
        t = t.set_index("cấu hình")[["side", "repeats", "decisions", "opponent_strategies", "losses", "repeats_with_loss"]]
        t.columns = ["bên", "số lần lặp", "số quyết định MCTS", "số chiến lược đối thủ", "số ván thua", "số lần lặp có thua"]
        out += ["## H2. Duyệt vét cạn mọi chuỗi nước đi của đối thủ (3x3)\n", md_table(t), ""]
    i = read("I_five_in_row.csv")
    if i is not None:
        i = i.fillna("")
        t = i.set_index("player")[["experiment", "opponent", "budget", "games", "win", "draw", "loss", "avg_iter_per_move", "sec_per_game"]]
        out += [f"## I. Luật 5 quân, bàn {i.board.iloc[0]}\n", md_table(t), ""]
    meta = os.path.join(RES, "meta.json")
    if os.path.exists(meta):
        import json
        with open(meta, encoding="utf-8") as fh:
            runs = json.load(fh).get("runs", [])
        if runs:
            last = runs[-1]
            out += ["## Thông tin tái lập (meta.json)\n",
                    f"- Python {last['python']} ({last['implementation']}), {last['platform']}",
                    f"- CPU: {last['cpu']} ({last['cpu_count']} nhân)",
                    f"- seed = {last['seed']}, số ván mỗi cấu hình = {last['games_per_config']}, "
                    f"bàn 10x10: {last['games_big_board']} ván, {last['time_per_move']}s/nước",
                    f"- git commit: {last['git_commit']}" + (" (có thay đổi chưa commit)" if last.get('git_dirty') else ""),
                    ""]

    path = os.path.join(RES, "summary_tables.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print("  ->", path)


if __name__ == "__main__":
    print("Vẽ đồ thị...")
    for fn in (plot_A, plot_B, plot_C, plot_D, plot_E, plot_F, plot_G, plot_H, plot_I):
        fn()
    make_tables()
