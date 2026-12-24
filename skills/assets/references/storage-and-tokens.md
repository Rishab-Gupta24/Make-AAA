# Less disk, fewer tokens

What studios do, what of it helps a small one, and what was measured here on two real Unreal projects of 12 and 17 GB made mostly by scripts.

## Where the disk goes

| | Share | What helps |
| :--- | :--- | :--- |
| Files the engine makes again: `Intermediate`, `Binaries`, `Saved/Cooked`, `Saved/StagedBuilds` | **48% and 81%** | Remove when space is short, with the engine closed. The next build takes longer. A bought plugin without its code keeps its `Binaries` |
| Work files between two steps (`.pkl`, `.npz`, `.npy`) | 9% and 17% | Write them packed (`numpy.savez_compressed`, `gzip`). They come from a script, so they need a recipe and no place in git |
| History in git | 0% and 17% | Never put made files in. Large hand-made ones through Git LFS |
| The same file twice | **under 1%** | Hardly worth the effort. `stock.py check` names them |
| Pictures in PNG | 2 to 3% | Little to win without loss |

So the advice one reads most, storing equal files once, saves next to nothing here. **Look with `recipes.py space` before you clean up anything.**

`recipes.py pack` on a copy of 217 MB of work files and models: 157 MB afterwards, every byte the same.

## What studios do, in small

| Studio | Here |
| :--- | :--- |
| A cache that knows each file by the fingerprint of what it was made from, so that nobody makes it twice (Unreal's derived data, Unity's build cache) | `recipes.py`: fingerprint of command and sources |
| Shared store on a server | Not needed alone. With several people Unreal's own Zen server |
| Version control that stores only the changed pieces of large files (Perforce, Epic's Lore, Hugging Face's Xet) | Git with LFS stores a changed file whole each time. Fine for some gigabytes. When large files change daily, look at Lore |
| Materials as one parent with many children, textures shared by a whole kit | One set of materials per kit, colour and wear as numbers. See `make-aaa:workshop` |
| One tree placed ten thousand times | Instances. The land tool gives places, never copies |
| An asset database that people ask instead of browsing folders | `stock.py find`, `tree.py find` |

**A warning from Unity's manual:** a build that comes out different each time makes such a cache lie. That is why `drop` wants a proof first.

## Where the tokens go

1. **Making things that are there.** `stock.py find` first.
2. **Reading what a tool could say in a line.** Folder lists, logs, whole JSON files. Print the answer, keep the rest in a file.
3. **Pictures one by one.** One sheet with numbers under each.
4. **Briefs that carry everything.** `tree.py brief` gives the thing, its room and the facts it reads, no more.
5. **A large model for small work.** Makers and scouts run on a smaller one.
6. **Doing it again because it isn't known whether it changed.** Recipes know.

Idea behind it: keep names and paths at hand and load the content only when it is needed ([Anthropic on context](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)).

More: [Unreal's derived data cache](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-derived-data-cache-in-unreal-engine), [Unity on builds that repeat](https://docs.unity3d.com/Manual/build-deterministic-assetbundles-addressables.html), [Lore tried out](https://dev.classmethod.jp/en/articles/lore-vs-perforce-svn-git-binary-workflow/), [Xet](https://huggingface.co/docs/hub/xet/deduplication), [storing by content](https://seanmiddleditch.github.io/asset-storage-cas).
