---
title: 'C# native interop: 10 years of lessons with Box2DCS and Crunch'
date: '2025-08-02'
tag: 'C# / C++'
excerpt: 'Calling C++ from C# is the easy part. The hard part is agreeing on who cleans up the memory.'
---

Two people share a kitchen, and there is a plate on the table. If each one thinks that the other will clear it, the plates pile up. If one of them clears it while the other is still eating, that is worse.

C# and C++ share memory in the same way. I have spent ten years making one call the other, and the bugs I remember are not about a function that I could not call. They are about a plate.

## Two languages, two habits

A program asks for memory when it needs to hold something, and somebody has to give that memory back.

In C#, you rarely think about it. A part of .NET called the _garbage collector_ goes around the table and takes the plates that nobody uses. In C and C++, nobody goes around. The code that asks for memory must also say when to free it.

Each habit works well at home. The trouble starts when a piece of memory crosses from one side to the other, because the garbage collector does not see what C++ is doing, and C++ does not know that a garbage collector exists.

![Three cases of a block of memory shared by C# and C++. In the first, nobody clears it and the blocks pile up. In the second, C# clears it too early and C++ reads a block that is gone. In the third, the block has 1 owner, C#, which clears it when C++ has finished.](/blog/csharp-interop-owners.svg)

*Figure 1. The two mistakes, and the agreement that prevents them.*

Neither side reports the mistake. The first one is a program that uses a little more memory every hour. The second one is a crash, often far from the line that caused it.

## Three libraries, three answers

The code that connects the two languages is called a _binding_. Three of mine are open source, and each one answers the question "who clears the plate?" in a different way.

**Nothing changes hands.** [ManagedCrunch](https://github.com/jacano/ManagedCrunch) decompresses textures, the images that 3D graphics use. C# brings both plates, one with the compressed image and one empty, and C++ only borrows them during the call:

```csharp
fixed (byte* src = compressed)
fixed (byte* dst = result)
{
    CrunchPInvoke.crn_decompress(src, compressedSize, dst, resultSize);
}
```

The garbage collector can move things around while it cleans. The word `fixed` tells it to leave these two where they are until the call ends. This is the simplest case, because after the call there is nothing left to agree on.

**Each side clears its own.** [ManagedXZLZMA](https://github.com/jacano/ManagedXZLZMA) decompresses a file piece by piece, so the C library has to remember where it was between one call and the next. When C# closes the file, it frees the memory that it asked for, and it calls the library so that the library frees the rest.

**It depends on the object.** [Box2DCS](https://github.com/jacano/Box2DCS) connects C# to Box2D, a physics engine. You create a world, and you must clear it. But the bodies inside belong to the world, and it clears them itself. So every C# object carries a small mark that says "this one is mine" or "this one is not".

## Agree before you write

My usual rule is simple: the native side, the C or C++ one, allocates the memory, and C# decides when to dispose of it. .NET has two tools for that. `IDisposable` gives an object a clear moment to clean up, and `SafeHandle` cleans up even if somebody forgets.

The rule matters less than having one. Decide who owns each piece of memory, and write it down before you write the binding.

Three other decisions are cheaper at the start:

- **How to call.** If the library has plain C functions, use _P/Invoke_: you declare the function in C#, and .NET makes the call. It works on every platform. For complicated C++ classes, _C++/CLI_ is quicker, but it ties you to Windows. If C++ has to call C#, look at DNNE and NativeAOT.
- **How many copies.** A binding usually gets slow because it copies the same data twice, once to an intermediate place and once to the final one. Pass a pointer to the original when you can, as in the example above. Then measure, because instinct is a poor judge of a copy.
- **Where it runs.** The same C# code can run on many systems, but the native library needs a build for each one: `win-x64`, `linux-x64`, `osx-arm64`. Test those packages in an automatic build, not only on your machine.

## The idea to keep

The call between two languages is one line of code. The agreement behind it is the real work, and no compiler checks it for you.

So before you ask "how do I call this function?", ask "whose plate is this?".
