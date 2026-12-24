---
title: 'C# native interop: 10 years of lessons with Box2DCS and Crunch'
date: '2025-08-02'
tag: 'C# / C++'
excerpt: 'Notes from ten years of making C# call C and C++, and the memory mistakes that I remember.'
---

Your C# program calls a C++ library, and it works. Hours later, the same program uses far more memory than it should. Or it crashes, on a line that has nothing to do with that library.

I have spent ten years making C# call C and C++. The bugs I remember are not about a function that I could not call. They are about memory that nobody freed, or that somebody freed too early.

## Two languages, two rules

A program asks for memory when it needs to hold something, and somebody has to give that memory back.

In C#, you rarely think about it. A part of .NET called the _garbage collector_ finds the memory that nobody uses and frees it. C and C++ have no garbage collector. The code that asks for memory must also say when to free it.

Each rule works well inside its own language. The trouble starts when both languages use the same block of memory, because the garbage collector does not see what C++ is doing, and C++ does not know that a garbage collector exists.

![Three cases of a block of memory shared by C# and C++. In the first, nobody frees it and the program uses more and more memory. In the second, C# frees it too early and C++ reads memory that is no longer valid. In the third, C# is responsible for the block and frees it when C++ has finished.](/blog/csharp-interop-owners.svg)

*Figure 1. The two mistakes, and the rule that prevents them.*

Neither side reports the mistake. The first one is a program that uses a little more memory every hour. The second one is a crash, often far from the line that caused it.

## Three libraries, three answers

The code that connects the two languages is called a _binding_. Three of mine are open source, and each one answers the question "who frees the memory?" in a different way.

**C# owns everything.** [ManagedCrunch](https://github.com/jacano/ManagedCrunch) decompresses textures, the images that 3D graphics use. C# creates both blocks of memory, one with the compressed image and one for the result, and C++ uses them only during the call:

```csharp
fixed (byte* src = compressed)
fixed (byte* dst = result)
{
    CrunchPInvoke.crn_decompress(src, compressedSize, dst, resultSize);
}
```

The garbage collector can move a block to another address while it works. The word `fixed` tells it to keep these two in place until the call ends. This is the simplest case, because C++ keeps nothing after the call.

**Each side frees its own.** [ManagedXZLZMA](https://github.com/jacano/ManagedXZLZMA) decompresses a file piece by piece, so the C library has to remember where it was between one call and the next. When C# closes the file, it frees the memory that it asked for, and it calls the library so that the library frees the rest.

**It depends on the object.** [Box2DCS](https://github.com/jacano/Box2DCS) connects C# to Box2D, a physics engine. You create a physics world, and you must free it. But the bodies inside belong to that world, and Box2D frees them with it. So every C# object keeps a true or false value that says if C# has to free the native one.

## What works for me

This is the rule that I usually follow: the native side, the C or C++ one, allocates the memory, and C# decides when to dispose of it. .NET has two tools for that. `IDisposable` gives an object a clear moment to clean up, and `SafeHandle` cleans up even if somebody forgets.

It is not the only possible rule, and two of the libraries above do it in another way. What removed most of my bugs was to decide who owns each piece of memory, and to write it down.

I also try to decide three other things before I write the binding, because it is expensive to change them later:

- **How to call.** If the library has plain C functions, I use _P/Invoke_: you declare the function in C#, and .NET makes the call. It works on every platform. For complicated C++ classes, _C++/CLI_ is quicker, but it ties you to Windows. If C++ has to call C#, there are DNNE and NativeAOT.
- **How many copies.** A binding usually gets slow because it copies the same data twice, once to an intermediate place and once to the final one. I pass a pointer to the original when I can, as in the example above. Then I measure, because I cannot guess what a copy costs.
- **Where it runs.** The same C# code can run on many systems, but the native library needs a build for each one: `win-x64`, `linux-x64`, `osx-arm64`. I test those packages in an automatic build, not only on my machine.

## What I learned

The call between two languages is one line of code. For me, the difficult part has been to decide who frees the memory, because no compiler checks that decision.

So before I ask "how do I call this function?", I try to ask "who frees this memory, and when?".
