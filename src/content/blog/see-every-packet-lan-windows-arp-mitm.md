---
title: 'See every packet on your LAN from Windows'
date: '2026-09-16'
tag: 'Networking'
excerpt: 'Your camera promises privacy. You do not have to believe it: you can stand in the middle and look at what it sends.'
---

> **Run this only on your own network, or on a network where you have written permission.** This technique, ARP spoofing, interrupts the traffic of another device. On a network that is not yours, it is a crime. This is a guide for your own lab.

There is a camera in your living room. Its maker promises that it respects your privacy. Is it sending something right now?

I have a Tapo camera at home, and I wanted evidence rather than a promise. So I put my computer between the camera and the internet, and I waited.

When nobody was using it, the camera sent one very small message every 55 seconds, the kind that only says "I am still here". No image. No sound. When I opened the app, the traffic jumped to megabytes, and every destination in that capture had its explanation in the use of the app.

A privacy policy tells you what a maker says. This tells you what the device does.

## Why you see nothing at first

Your computer and the camera share a network, so you could expect to see its messages. You do not.

The _switch_, the part that connects your devices, works like a good mail carrier. It knows which door belongs to each one, and it puts every letter in the right mailbox. Yours never receives the letters of the camera. That is good for privacy, and bad for your question.

So it is not enough to look harder. You need the letters to pass through your hands.

## The question that anybody can answer

To reach the internet, the camera sends everything to the router. First it has to find it, so it asks the whole network out loud: "Who is the router?"

This question and its answer are called _ARP_. And ARP has a weakness: it does not check who answers. There is no password and no signature. The camera believes what it hears.

So your computer tells the camera, "I am the router". Then it tells the router, "I am the camera". Both believe it, and from then on each letter passes through you before it continues its way.

![Two drawings of the same network. In the first, the camera talks to the router directly and your computer sees nothing. In the second, your computer has told the camera that it is the router, and the router that it is the camera, so the traffic passes through your computer in both directions.](/blog/arp-mitm-flow.svg)

*Figure 1. Above, the normal path. Below, the path after the 2 false answers.*

This is called _ARP spoofing_, and the place that you now have is the _man in the middle_.

## You read the envelope, not the letter

Most devices encrypt what they send, so you will not see the content. You see the outside of the envelope: where it goes, how big it is and when it leaves.

It is more than it seems. A camera that sends video cannot hide it, because video is big. A few bytes every 55 seconds cannot be a film of your living room.

## Try it in your lab

You need a Windows computer with administrator rights, and 3 tools.

**1. Wireshark**, to read what you capture:

```powershell
winget install --id WiresharkFoundation.Wireshark --silent
```

**2. Npcap**, the driver that lets a program see the raw traffic. This installation of Wireshark does not include it. Download it from [npcap.com](https://npcap.com/) and run the normal installer, because the silent one did not work for me. Mark **"Install Npcap in WinPcap API-compatible Mode"**.

**3. Python and Scapy**, to send the answers and pass the letters on. With Python 3 installed:

```powershell
python -m pip install scapy
```

Check that Scapy can see your network cards through Npcap. This prints their names:

```powershell
python -c "from scapy.all import conf; conf.use_pcap=True; from scapy.arch.windows import get_windows_if_list; print([i['name'] for i in get_windows_if_list()])"
```

Now download my script, which does the work in the middle:

```powershell
git clone https://github.com/jacano/arp-mitm-windows
cd arp-mitm-windows
```

You need 2 addresses, the one of the device and the one of the router, and the name of your network card. `arp -a` lists the addresses that your computer knows, and `Get-NetAdapter` gives the name of the card. The [README](https://github.com/jacano/arp-mitm-windows) shows how to find a device that is not in the list.

> **Important:** the traffic of the device can stop while the script runs. Use a separate lab network, and only devices that you own or are authorized to test.

Open a terminal as administrator, and change the 2 addresses for yours:

```powershell
python mitm.py --target 192.168.1.84 --gateway 192.168.1.1 --iface Ethernet --out victim.pcap
```

The script repeats the 2 false answers every 1.5 seconds, passes on every message, and saves a copy in `victim.pcap`. It also prints the names of the servers as they appear. It stops after 5 minutes, and `--duration` changes that time in seconds.

To see who the device talked to, and how much:

```powershell
tshark -r victim.pcap -n -q -z conv,tcp
```

If `tshark` is not found, open the file with Wireshark.

## Leave the network as you found it

To stop earlier, press Ctrl+C and wait. The script then tells both sides the truth, and they talk directly again.

Do not close the window or kill the process. Without that last step, the camera keeps sending its letters to a computer that no longer passes them on, until the false answer expires. If that happens, restart the device, or clear the entry with `arp -d <ip>` where you can. In all cases, check at the end that both sides have the correct address again.

## What it cannot tell you

- It does not show the content, only the envelope.
- It works with IPv4. A device that uses IPv6 asks its question in another way, and this script does not see it.
- Some professional networks detect the false answers and block them.
- My capture is of one camera. It says nothing about another model, or about the next update.
- In my test the connections continued without interruptions, but I did not check whether the app or the maker can notice it.

One technical note, if you want to build your own. Windows can forward traffic by itself, but with a single network card it did not work for me. That is why the script passes each message on: it changes only the address of the next stop, and leaves the rest as it was.

## The idea to keep

A home network runs on trust. A device asks a question, and it believes whoever answers.

That is a weakness, and it is why you do this only at home. But in your own home it also works in your favor. You do not have to believe what a device promises. You can stand in the middle and look.

If you prefer a finished tool with an interface, look at [bettercap](https://www.bettercap.org/).
