---
layout: post
title: "Six Floppies and Honest Comments"
date: 2026-12-29 10:45:00 -0500
type: short
tags: [history, Microsoft, Windows]
---

On Christmas Day somebody uploaded a 1997 IBM CD to the Internet Archive, and inside it was the [source code for Windows 3.1](https://www.notebookcheck.net/Windows-3-1-source-code-leaks-on-the-Internet-Archive-via-an-old-IBM-OS-2-disc.1488345.0.html). Not IBM's finished version for OS/2, either. Developers who dug through the 15,071 files say it is Microsoft's original March 1992 release tree, Build 103, largely untouched. People have already compiled it into a working Windows 3.1 that boots straight from MS-DOS, which is a fine trick for code that shipped on six floppy disks when I was writing DOS applications for a living.

The best parts are the human leftovers. The comments carry blunt remarks and swearing from engineers who never expected outsiders to read them, including a 1990 warning not to delete a critical workaround. Program Manager fake-paints its background so users have something pleasant to stare at while Windows reads group files from a slow disk. There is a file of intern lunch emails kept as test data for a compression algorithm. Thirty-four years later, the code still reads like people.

It also preserves the evidence. Microsoft Diagnostics carries an undocumented flag to get past the AARD check, the encrypted code in Windows 3.1 betas that threw fake errors on rival DR-DOS and ended in a 280 million dollar antitrust settlement. The code is still copyrighted, so Wine and ReactOS cannot touch it, and Microsoft has never open-sourced a complete Windows. For now it sits on the Archive for reading and tinkering, a time capsule from the era when an operating system fit on six floppies and the comments were honest.
