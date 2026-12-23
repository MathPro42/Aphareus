# Aphareus

Aphareus is a UCI chess engine written in Rust, with no external crates. It plays standard chess and Chess960.
The long-term goal is to pass 3000 Elo with a modern search and an NNUE evaluation.

## Elo

![Estimated Elo of Aphareus by version](https://raw.githubusercontent.com/MathPro42/Aphareus/stats/rating.svg)

The elo is estimated on each tag on `main` against Stockfish 18. The bars are the 95% margins. The numbers are in [ratings.csv](https://github.com/MathPro42/Aphareus/blob/stats/ratings.csv).

## Build
 
You need [Rust](https://rustup.rs). With rustup, the version pinned in `rust-toolchain.toml` is installed automatically.
 
```sh
git clone https://github.com/MathPro42/Aphareus.git
cd Aphareus
cargo build --release -p aphareus
```
 
The binary is `target/release/aphareus`.

## Play
 
Aphareus has no board of its own: add the binary as a UCI engine in a chess GUI .
 
You can also talk to it directly but it's not really practical for a human :).
 
```
position startpos moves e2e4
go movetime 1000
```

## What is implemented
 
- **Board:** bitboards with a mailbox, magic bitboards for sliding pieces, Zobrist hashing, copy-make
- **Move generation:** fully legal, checked against perft counts for standard chess and Chess960
- **Search:** iterative deepening, fail-soft alpha-beta, quiescence search with MVV-LVA ordering, detection of repetitions, the fifty-move rule and insufficient material
- **Evaluation:** material and piece-square tables, blended between middlegame and endgame
 
Planned: transposition table, better move ordering, principal variation search, pruning and reductions, multithreaded search, NNUE.


## License
 
Aphareus is released under the [GNU General Public License v3](LICENSE).
