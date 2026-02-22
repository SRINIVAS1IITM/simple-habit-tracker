# Assignment 4 Lab Report: QFT and Quantum Phase Estimation Applications

## Theory

### Problem 1: Order finding via Quantum Phase Estimation (QPE)

Given composite integer \(N\) and \(x\) such that \(\gcd(x,N)=1\), define modular multiplication unitary
\[
U_x|y\rangle = |xy \bmod N\rangle,
\]
with computational basis states encoded on \(n=\lceil\log_2 N\rceil\) work qubits.

If \(r\) is the multiplicative order of \(x\) modulo \(N\), then
\[
x^r \equiv 1 \pmod N,
\]
and eigenvalues of \(U_x\) are of form
\[
\lambda_s = e^{2\pi i s/r},\qquad s=0,1,\dots,r-1.
\]
QPE estimates phase \(\phi=s/r\), and continued fractions recover \(r\).

#### Step-wise derivation for Shor order relation
1. Modular sequence is periodic: \(1, x, x^2, \dots\) modulo \(N\).
2. Smallest \(r\) such that \(x^r\equiv1\) is period of sequence.
3. If \(r\) is even and \(x^{r/2}\not\equiv -1\pmod N\), then
   \[
   x^r-1=(x^{r/2}-1)(x^{r/2}+1)\equiv0\pmod N.
   \]
4. Therefore nontrivial factors obtained as
   \[
   p=\gcd(x^{r/2}-1,N),\quad q=\gcd(x^{r/2}+1,N).
   \]

#### Orders for \(N=15\)
- \(x=2\): \(2^4=16\equiv1\Rightarrow r=4\)
- \(x=4\): \(4^2=16\equiv1\Rightarrow r=2\)
- \(x=7\): \(7^2=49\equiv4,\;7^4\equiv16\equiv1\Rightarrow r=4\)
- \(x=8\): \(8^2=64\equiv4,\;8^4\equiv16\equiv1\Rightarrow r=4\)
- \(x=11\): \(11^2=121\equiv1\Rightarrow r=2\)
- \(x=13\): \(13^2=169\equiv4,\;13^4\equiv1\Rightarrow r=4\)

Hence:
\[
r(2)=4,\;r(4)=2,\;r(7)=4,\;r(8)=4,\;r(11)=2,\;r(13)=4.
\]

#### QPE vs order-finding circuit difference
- **Generic QPE** estimates phase of any unitary \(U\) for known eigenstate \(|\psi\rangle\).
- **Order-finding** is a special QPE where \(U=U_x\) (modular multiplication), and the work register starts in \(|1\rangle\). The state \(|1\rangle\) decomposes as superposition of eigenvectors, yielding peaks at rational phases \(s/r\).

#### Factors of 15 from recovered orders
For \(x=2, r=4\): \(x^{r/2}=4\)
\[
\gcd(4-1,15)=3,\qquad \gcd(4+1,15)=5.
\]
Thus \(15=3\times5\).

Also valid using \(x=11, r=2\):
\[
\gcd(11-1,15)=5,\quad \gcd(11+1,15)=3.
\]

#### Additional composites (quantum-order-finding-compatible choices)
- \(N=21, x=2, r=6\): \(2^3=8\), factors \(\gcd(7,21)=7\), \(\gcd(9,21)=3\).
- \(N=33, x=5, r=10\): \(5^5\equiv23\), factors \(\gcd(22,33)=11\), \(\gcd(24,33)=3\).
- \(N=35, x=2, r=12\): \(2^6\equiv29\), factors \(\gcd(28,35)=7\), \(\gcd(30,35)=5\).
- \(N=65, x=3, r=12\): \(3^6\equiv14\), factors \(\gcd(13,65)=13\), \(\gcd(15,65)=5\).

---

### Problem 2: QPE for Hamiltonian eigenvalue estimation

Given
\[
H=H_1+H_2,
\]
\[
H_1=-0.01I_4-0.005(Z\otimes I + I\otimes Z),
\]
\[
H_2=-0.01(Y\otimes Y+X\otimes X).
\]

In basis \(\{|00\rangle,|01\rangle,|10\rangle,|11\rangle\}\):
- \(Z\otimes I + I\otimes Z = \operatorname{diag}(2,0,0,-2)\).
- \(X\otimes X + Y\otimes Y = 2(|01\rangle\langle10|+|10\rangle\langle01|)\).

Therefore
\[
H=
\begin{bmatrix}
-0.02 & 0 & 0 & 0\\
0 & -0.01 & -0.02 & 0\\
0 & -0.02 & -0.01 & 0\\
0 & 0 & 0 & 0
\end{bmatrix}.
\]

The \(|01\rangle,|10\rangle\) block has eigenpairs:
- symmetric \((|01\rangle+|10\rangle)/\sqrt2\): eigenvalue \(-0.03\),
- antisymmetric \((|01\rangle-|10\rangle)/\sqrt2\): eigenvalue \(+0.01\).

Together with diagonal states:
- \(|00\rangle\to -0.02\),
- \(|11\rangle\to 0\).

So spectrum is
\[
\boxed{\{-0.03,-0.02,0,0.01\}}.
\]

Time-evolution unitary used in QPE:
\[
U=e^{-iH}.
\]
If \(H|\psi_j\rangle=\lambda_j|\psi_j\rangle\), then
\[
U|\psi_j\rangle=e^{-i\lambda_j}|\psi_j\rangle=e^{2\pi i\phi_j}|\psi_j\rangle,
\]
with
\[
\phi_j = -\lambda_j/(2\pi) \mod 1.
\]
For \(\lambda=-0.03\): \(\phi\approx0.00477465\).

## Circuit

The script builds and saves:
1. **Order-finding QPE circuits** for each \((N,x)\), with controlled \(U_x^{2^k}\) and inverse QFT.
2. **Hamiltonian QPE circuit** using prepared eigenvector \((|01\rangle+|10\rangle)/\sqrt2\).

Circuit rendering is done with Qiskit Matplotlib drawer (`draw('mpl')`) through generated figures.

## Code

Full Qiskit implementation is provided in:
- `quantum_assignment_qiskit.py`

It includes:
- construction of permutation-unitary \(U_x\) for modular multiplication,
- QPE circuit synthesis,
- transpilation with basis gates `["rz","sx","x","cx"]`,
- ideal and noisy Aer simulations,
- depolarizing noise model,
- histogram generation,
- extraction of order from measured phase via continued fractions.

## Simulation

### Intended workflow (automated in script)
1. Build circuit.
2. Transpile and report depth.
3. Run ideal AerSimulator.
4. Run noisy AerSimulator (depolarizing).
5. Plot and compare histograms.

## Noise Analysis

With depolarizing channels:
- main phase peaks broaden,
- probability mass spreads to neighboring/incorrect bitstrings,
- success probability of exact \(r\) recovery decreases,
- deeper modular exponentiation circuits suffer more fidelity loss.

This is especially relevant for order finding because controlled powers \(U^{2^k}\) quickly increase depth and two-qubit gate count, making noise accumulation significant.

## Result

### Analytical results (validated by number-theoretic derivation)
- For \(N=15\), orders for \(x=2,4,7,8,11,13\): \(4,2,4,4,2,4\).
- Nontrivial factors from order relation: \(15=3\times5\).
- Additional composites:
  - \(21=3\times7\),
  - \(33=3\times11\),
  - \(35=5\times7\),
  - \(65=5\times13\).
- Hamiltonian eigenvalues: \(-0.03,-0.02,0,0.01\), with corresponding eigenvectors as derived.

## Conclusion

The assignment demonstrates that order finding is a specialized QPE instance where modular multiplication unitaries encode periodicity in phase. Once phase is estimated, continued fractions recover order \(r\), enabling factor extraction through gcd identities. For the two-qubit Hamiltonian, QPE maps energy eigenvalues to measurable phases of \(e^{-iH}\). In realistic noisy settings, depolarization weakens phase concentration and reduces estimation precision, highlighting the need for shallower decompositions and error mitigation in practical quantum algorithms.
