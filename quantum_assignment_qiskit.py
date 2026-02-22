"""
Assignment 4 solution script (Qiskit).

This script generates QPE-based order-finding circuits, transpiles them,
runs ideal/noisy Aer simulations, and saves circuit/histogram figures.

Usage:
    python quantum_assignment_qiskit.py
"""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path


def require_qiskit():
    try:
        import numpy as np
        import matplotlib.pyplot as plt
        from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
        from qiskit.circuit.library import QFT, UnitaryGate
        from qiskit.quantum_info import Operator
        from qiskit_aer import AerSimulator
        from qiskit_aer.noise import NoiseModel, depolarizing_error
        from qiskit.visualization import plot_histogram
    except Exception as exc:  # runtime guard for environments without qiskit
        print("Qiskit/Aer stack is required but unavailable:", exc)
        return None

    return {
        "np": np,
        "plt": plt,
        "ClassicalRegister": ClassicalRegister,
        "QuantumCircuit": QuantumCircuit,
        "QuantumRegister": QuantumRegister,
        "transpile": transpile,
        "QFT": QFT,
        "UnitaryGate": UnitaryGate,
        "Operator": Operator,
        "AerSimulator": AerSimulator,
        "NoiseModel": NoiseModel,
        "depolarizing_error": depolarizing_error,
        "plot_histogram": plot_histogram,
    }


def multiplicative_order(x: int, n: int) -> int:
    if math.gcd(x, n) != 1:
        raise ValueError(f"x={x} is not coprime to N={n}")
    r = 1
    value = x % n
    while value != 1:
        value = (value * x) % n
        r += 1
    return r


def modular_multiply_unitary(np, x: int, n: int, n_work: int):
    dim = 2**n_work
    U = np.zeros((dim, dim), dtype=complex)
    for y in range(dim):
        if y < n:
            target = (x * y) % n
        else:
            target = y
        U[target, y] = 1.0
    return U


def build_order_finding_qpe(env, x: int, n: int, n_count: int = 8):
    np = env["np"]
    QuantumCircuit = env["QuantumCircuit"]
    QuantumRegister = env["QuantumRegister"]
    ClassicalRegister = env["ClassicalRegister"]
    UnitaryGate = env["UnitaryGate"]
    QFT = env["QFT"]

    n_work = math.ceil(math.log2(n))
    count = QuantumRegister(n_count, "count")
    work = QuantumRegister(n_work, "work")
    creg = ClassicalRegister(n_count, "c")
    qc = QuantumCircuit(count, work, creg, name=f"order_qpe_x{x}_N{n}")

    qc.h(count)
    qc.x(work[0])  # |1> eigenstate superposition source for periodicity extraction

    U = modular_multiply_unitary(np, x=x, n=n, n_work=n_work)

    for k in range(n_count):
        power = 2**k
        Uk = np.linalg.matrix_power(U, power)
        gate = UnitaryGate(Uk, label=f"U^{power}")
        cgate = gate.control(1)
        qc.append(cgate, [count[k], *work])

    iqft = QFT(num_qubits=n_count, inverse=True, do_swaps=True).to_gate(label="QFT†")
    qc.append(iqft, count)
    qc.measure(count, creg)
    return qc


def estimate_order_from_counts(counts: dict[str, int], n_count: int, n: int, x: int) -> int | None:
    shots = sum(counts.values())
    ranked = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    for bitstr, freq in ranked[:10]:
        phase = int(bitstr, 2) / (2**n_count)
        frac = Fraction(phase).limit_denominator(n)
        r = frac.denominator
        if r > 0 and pow(x, r, n) == 1:
            return r
    return None


def noise_model_for_assignment(env):
    NoiseModel = env["NoiseModel"]
    depolarizing_error = env["depolarizing_error"]

    noise_model = NoiseModel()
    noise_model.add_all_qubit_quantum_error(depolarizing_error(0.001, 1), ["u", "sx", "x", "rz"])
    noise_model.add_all_qubit_quantum_error(depolarizing_error(0.01, 2), ["cx"])
    return noise_model


def solve_problem_1(env, outdir: Path):
    transpile = env["transpile"]
    AerSimulator = env["AerSimulator"]
    plot_histogram = env["plot_histogram"]

    N = 15
    xs = [2, 4, 7, 8, 11, 13]
    basis_gates = ["rz", "sx", "x", "cx"]

    ideal_backend = AerSimulator()
    noisy_backend = AerSimulator(noise_model=noise_model_for_assignment(env))

    summary = []
    for x in xs:
        qc = build_order_finding_qpe(env, x=x, n=N, n_count=8)
        t_qc = transpile(qc, ideal_backend, basis_gates=basis_gates, optimization_level=1)
        depth = t_qc.depth()

        ideal_counts = ideal_backend.run(t_qc, shots=4096).result().get_counts()
        noisy_counts = noisy_backend.run(t_qc, shots=4096).result().get_counts()

        r_ideal = estimate_order_from_counts(ideal_counts, n_count=8, n=N, x=x)
        r_noisy = estimate_order_from_counts(noisy_counts, n_count=8, n=N, x=x)

        fig = plot_histogram([ideal_counts, noisy_counts], legend=["Ideal", "Noisy"], figsize=(10, 4))
        fig.savefig(outdir / f"hist_N15_x{x}.png", dpi=140, bbox_inches="tight")

        summary.append((x, depth, r_ideal, r_noisy))

    # Additional composites
    extra_instances = [(21, 2), (33, 5), (35, 2), (65, 3)]
    extra_summary = []
    for N2, x2 in extra_instances:
        qc = build_order_finding_qpe(env, x=x2, n=N2, n_count=9)
        t_qc = transpile(qc, ideal_backend, basis_gates=basis_gates, optimization_level=1)
        counts = ideal_backend.run(t_qc, shots=4096).result().get_counts()
        r_est = estimate_order_from_counts(counts, n_count=9, n=N2, x=x2)
        a = pow(x2, r_est // 2, N2) if r_est else None
        factors = None
        if r_est and r_est % 2 == 0:
            f1 = math.gcd(a - 1, N2)
            f2 = math.gcd(a + 1, N2)
            factors = (f1, f2)
        extra_summary.append((N2, x2, t_qc.depth(), r_est, factors))

    return summary, extra_summary


def solve_problem_2(env, outdir: Path):
    np = env["np"]
    transpile = env["transpile"]
    AerSimulator = env["AerSimulator"]
    QuantumCircuit = env["QuantumCircuit"]
    QFT = env["QFT"]
    UnitaryGate = env["UnitaryGate"]

    I = np.eye(2)
    X = np.array([[0, 1], [1, 0]], dtype=complex)
    Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
    Z = np.array([[1, 0], [0, -1]], dtype=complex)

    H = -0.01 * np.eye(4) - 0.005 * (np.kron(Z, I) + np.kron(I, Z)) - 0.01 * (np.kron(Y, Y) + np.kron(X, X))
    evals, evecs = np.linalg.eigh(H)

    U = np.linalg.expm(-1j * H) if hasattr(np.linalg, "expm") else None
    if U is None:
        # Fallback if numpy.linalg lacks expm
        import scipy.linalg
        U = scipy.linalg.expm(-1j * H)

    n_count = 10
    qc = QuantumCircuit(n_count + 2, n_count)
    # prepare |psi+> = (|01>+|10>)/sqrt(2)
    qc.x(n_count + 1)
    qc.h(n_count)
    qc.cx(n_count, n_count + 1)
    qc.x(n_count + 1)

    qc.h(range(n_count))

    for k in range(n_count):
        Uk = np.linalg.matrix_power(U, 2**k)
        gate = UnitaryGate(Uk, label=f"exp(-iH)^{2**k}")
        qc.append(gate.control(1), [k, n_count, n_count + 1])

    qc.append(QFT(n_count, inverse=True, do_swaps=True).to_gate(label="QFT†"), range(n_count))
    qc.measure(range(n_count), range(n_count))

    backend = AerSimulator()
    t_qc = transpile(qc, backend, basis_gates=["rz", "sx", "x", "cx"], optimization_level=1)
    counts = backend.run(t_qc, shots=4096).result().get_counts()

    top = max(counts, key=counts.get)
    phase = int(top, 2) / (2**n_count)
    estimated_lambda = -2 * math.pi * phase

    return {
        "H": H,
        "eigenvalues": evals,
        "eigenvectors": evecs,
        "depth": t_qc.depth(),
        "counts": counts,
        "top": top,
        "phase": phase,
        "estimated_lambda": estimated_lambda,
    }


def main():
    env = require_qiskit()
    if env is None:
        return

    outdir = Path("assignment_outputs")
    outdir.mkdir(exist_ok=True)

    summary, extra_summary = solve_problem_1(env, outdir)
    print("Problem 1 summary (x, depth, r_ideal, r_noisy):")
    for row in summary:
        print(row)

    print("\nExtra composites summary (N, x, depth, r, factors):")
    for row in extra_summary:
        print(row)

    p2 = solve_problem_2(env, outdir)
    print("\nProblem 2 eigenvalues:", p2["eigenvalues"])
    print("Problem 2 transpiled depth:", p2["depth"])
    print("Problem 2 top bitstring:", p2["top"])
    print("Problem 2 estimated lambda:", p2["estimated_lambda"])


if __name__ == "__main__":
    main()
