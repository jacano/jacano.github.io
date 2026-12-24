---
title: 'See every packet on your LAN from Windows'
date: '2026-09-16'
tag: 'Networking'
excerpt: 'My camera promises privacy. This is how I looked at what it sends, on my own network.'
---

> **Run this only on your own network, or on a network where you have written permission.** This technique, ARP spoofing, interrupts the traffic of another device. On a network that is not yours, it is a crime. This is a guide for your own lab.

There is a camera in your living room. Its maker promises that it respects your privacy. Is it sending something right now?

I have a Tapo camera at home, and I wanted evidence rather than a promise. So I put my computer between the camera and the internet, and I waited.

When nobody was using it, the camera sent one very small message every 55 seconds, the kind that only keeps the connection open. No image. No sound. When I opened the app, the traffic jumped to megabytes.

It was a small test with one camera, but it showed me something that a privacy policy does not: what the device was sending at that moment. This is how I did it.

## Why you see nothing at first

The _switch_, the part that connects your devices, knows where each one is, and it sends every message only to the device that must receive it. The messages of the camera never reach your computer. That is good for privacy, and bad for your question.

So a capture program alone is not enough. First, the traffic of the camera has to go through your computer.

## The question that anybody can answer

To reach the internet, the camera sends everything to the router. First it needs the network address of the router, so it asks every device: "Who is the router?"

This question and its answer are called _ARP_, and nobody checks who answers. There is no password and no signature. The camera accepts the answer that arrives.

So your computer tells the camera, "I am the router". Then it tells the router, "I am the camera". Both accept it, and from then on every message goes through your computer before it continues.

![Two drawings of the same network. In the first, the camera talks to the router directly and your computer sees nothing. In the second, your computer has told the camera that it is the router, and the router that it is the camera, so the traffic passes through your computer in both directions.](/blog/arp-mitm-flow.svg)

*Figure 1. Above, the normal path. Below, the path after the 2 false answers.*

This is called _ARP spoofing_, and the position of your computer is called _man in the middle_.

## What you can see, and what you cannot

Most devices encrypt what they send, so you will not see the content. You see everything around it: where each message goes, how big it is and when it leaves.

A camera that sends video cannot hide it, because video is big. A few bytes every 55 seconds cannot be a film of your living room.

## Try it in your lab

You need a Windows computer with administrator rights, and 3 tools.

**1. Wireshark**, to read what you capture:

```powershell
winget install --id WiresharkFoundation.Wireshark --silent
```

**2. Npcap**, the driver that lets a program see the raw traffic. This installation of Wireshark does not include it. Download it from [npcap.com](https://npcap.com/) and run the normal installer, because the silent one did not work for me. Mark **"Install Npcap in WinPcap API-compatible Mode"**.

**3. Python and Scapy**, to send the false answers and forward the traffic. With Python 3 installed:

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

The script repeats the 2 false answers every 1.5 seconds, forwards every message, and saves a copy in `victim.pcap`. It also prints the names of the servers as they appear. It stops after 5 minutes, and `--duration` changes that time in seconds.

To see who the device talked to, and how much:

```powershell
tshark -r victim.pcap -n -q -z conv,tcp
```

If `tshark` is not found, open the file with Wireshark.

## Leave the network as you found it

To stop earlier, press Ctrl+C and wait. The script then sends the correct addresses to both sides, and they talk directly again.

Do not close the window or kill the process. Without that last step, the camera keeps sending its traffic to a computer that no longer forwards it, until the false answer expires. If that happens, restart the device, or clear the entry with `arp -d <ip>` where you can. In all cases, check at the end that both sides have the correct address again.

## What it cannot tell you

- It does not show the content, only the destination, the size and the time.
- It works with IPv4. A device that uses IPv6 asks its question in another way, and this script does not see it.
- Some professional networks detect the false answers and block them.
- My capture is of one camera. It says nothing about another model, or about the next update.
- In my test the connections continued without interruptions, but I did not check whether the app or the maker can notice it.

A technical note: Windows can forward traffic by itself, but with a single network card it did not work for me. That is why the script forwards each message, and changes only the network card addresses.

## What I learned

I wanted to know if my camera sends something when nobody is using it. It does: one very small message every 55 seconds. That is far too little for video, so during my test it was not sending images of my home.

I did not have to break any encryption to see it. The size and the timing of the messages were enough.

The same test also shows a weak point of a home network. Any device connected to it can answer in the name of the router, as my computer did. So a device that you do not trust could do this to the others, and that is a good reason to think about what you connect at home.
