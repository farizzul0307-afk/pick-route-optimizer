# pick-route-optimizer

Compares ways of ordering the stops on a warehouse picking trip. A picker starts at the depot, visits every shelf location on an order, and walks back. This is the kind of question behind pick path settings in warehouse management systems such as SAP WM.

Walking distance is measured around the shelves with a breadth first search on a grid, so it is real steps, not straight lines. The layout is an invented warehouse of five double shelf blocks with a cross aisle at each end. No real warehouse data is used.

## Methods

| Method | What it does |
|---|---|
| `as_given` | Visit in the order the order lines were printed |
| `nearest` | Always walk to the closest stop not yet visited |
| `nearest_2opt` | Start from `nearest`, then keep reversing parts of the route while that makes it shorter |
| `optimal` | Exact shortest round trip (Held-Karp), practical up to about 12 stops |

## Results

Random orders on the sample layout, average steps for the round trip:

**200 orders, 8 picks each (seed 1)**

| Method | Avg steps | Above optimal |
|---|---|---|
| as_given | 111.1 | 70.9% |
| nearest | 69.4 | 6.6% |
| nearest_2opt | 65.8 | 1.2% |
| optimal | 65.0 | 0% |

Printing pick lines in random order costs about 70% more walking than the best route. A plain nearest-stop rule removes most of that, and adding 2-opt gets within about 1% of the exact answer on these orders.

Rerun with `python picker.py --orders 200 --picks 8 --seed 1`. The numbers above come from that command. The `--picks` and `--seed` options change the order size and the random draw.

## Run it

```
python picker.py
python picker.py --picks 12 --orders 50 --seed 3
python -m unittest -v
```

Needs Python 3.8 or newer and nothing else.

## Tests

The tests check walking distances on a tiny layout, that the distance matrix is symmetric, that every method visits each stop exactly once, that `optimal` matches brute force over all orderings, and that results repeat for the same seed.

## Limits

One layout, one picker, no one-way aisles, no picking from both sides of an aisle at different heights, no batching of several orders. The "as given" case is random order, so the 70% figure shows the cost of an unsorted pick list, not of any particular real system.

MIT License.
