---

# Group Effect Applier

Apply a single effect layer across all visible child layers inside a selected group in Krita.

This script is meant for batch-processing layers when you want to reuse the same effect (paint layer, filter layer, etc.) across multiple layers inside a group without doing it manually one by one.

---

## What It Does

1. You select:

   * One **group layer** (target group)
   * One **effect layer** (paint layer, filter layer, etc.)

2. The script:

   * Iterates through all **visible child layers** inside the group
   * Duplicates the effect layer per child
   * Applies and merges it depending on layer type
   * Hides the original effect layer when done

Behavior varies slightly depending on the type of effect layer:

* If the effect layer is a **paint layer**, it duplicates and merges directly.
* If the effect layer is something else (e.g. filter), it uses a temporary grouping workaround to avoid merge bugs.
* If a child is itself a group, the effect is simply duplicated into that group.

---

## Typical Use Case

You have something like:

```
Character_Group
 ├── Body
 ├── Clothes
 ├── Hair
 ├── Face
```

And a separate layer:

```
Shadow_Overlay (multiply / clipped / etc.)
```

Instead of manually duplicating and merging that overlay into each visible layer, you run the script and it handles the batch process for you.

---

## How To Use

1. Open your document in Krita.
2. Select:

   * One **group layer**
   * One **effect layer**
3. Run the script.
4. Click **Select**.
5. Click **Execute**.

The original effect layer will be hidden after execution.

---

## Important Notes

* Only **visible child layers** inside the selected group are processed.
* Order of selection does not matter.
* The script does not undo-protect operations individually. Use Krita’s Undo if needed.
* Make sure your document is saved before large batch operations.

---

## Limitations

* Designed for structured group workflows.
* Not intended for cross-group propagation.
* No UI validation beyond basic checks.
* Assumes you understand how Krita layer merging behaves.

---

## Installation

1. Place the script inside your Krita Python scripts folder.
2. Restart Krita.
3. Run it from:

   ```
   Tools → Scripts
   ```

---

## Why This Exists

Manually duplicating and merging the same effect into multiple layers is repetitive and error-prone.
This script automates that process while preserving per-layer independence.

---


