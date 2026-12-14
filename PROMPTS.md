# Prompts

Everywhere you see `~~`, put your pod number. Copy the prompts into Notepad, press **Ctrl+H**, replace `~~` with your number (e.g. `61`), click **Replace All**, then run them. Only do this in Notepad, never in the autoconfig files:

```
python builder.py "<prompt>"              # writes the configs to out/pod~~/
python builder.py "<prompt>" --securecrt  # also types them in over the console cable
```

Each prompt below was run through Ollama, and the output was checked against the lab notes.

---

## 1. TASK1: collapsed backbone (both switches)

```
I want to configure my cisco switches. coretaas will have an ip of 10.~~.1.2 and corebaba is 10.~~.1.4
```

| Lab notes section | Device |
|---|---|
| Basic config (hostname, enable secret, console/vty, no logging, no domain lookup) | both |
| SVIs: VLAN 1 MGMTDATA, 10 WIRELESS, 50 IPCCTV, 100 VOICEVLAN | both |
| Gi0/1 routed uplink `10.~~.~~.4` | COREbaba |
| Trunk ports Fa0/10-12 | both |
| EtherChannel LACP (`channel-group 1 mode active`) | both |
| DHCP excluded .1-.100 and pools MGMTDATA, WIFIDATA, IPCCTV, VOICEVLAN (option 150) | COREbaba |
| VLANs 10, 50, 69, 70, 71, 100 | COREbaba (10/50/100 on COREtaas too) |
| Access ports: Fa0/2 and 0/4 Wi-Fi, Fa0/6 and 0/8 cameras, Fa0/3 CUCM, Fa0/5 and 0/7 phones | COREbaba |
| `ip routing` | COREbaba |
| `write memory` | both |

The last number of each IP sets that switch's address on every SVI. `coretaas ... 10.~~.1.3` puts COREtaas at `.3` everywhere.

Other ways to say it:

```
10.~~.1.2 for coretaas and 10.~~.1.4 for corebaba
configure core taas 10.~~.1.2 only
```

To skip the trunk and EtherChannel, add `no etherchannel`.

## 2. Camera MAC reservations

```
configure corebaba 10.~~.1.4 with ip cameras at 10.~~.50.6 mac 001a.2b3c.4d06 and 10.~~.50.8 mac 001a.2b3c.4d08
```

This makes `ip dhcp pool CAMERA6` and `CAMERA8` with `host` and `client-identifier 0100.1a2b.3c4d.06`. Use your camera's real MAC from its sticker or `show mac address-table`, or leave the MACs out and add `--learn-macs` to read them from COREbaba automatically.

A camera with no MAC becomes a comment instead. The notes' `client-identifier 001a.xxxx.yyyy` is rejected by IOS, so it isn't used.

Add-ons:

```
... on Fa0/9                         put a camera on a different port
... and block them from wifi         VLAN access-map that drops Wi-Fi to the cameras' web pages
```

## 3. SSH, OSPF and default route on COREbaba

```
configure corebaba 10.~~.1.4 with ospf, ssh, and a default route to the edge
```

| Words | Adds |
|---|---|
| `ssh` | `username admin privilege 15 secret pass`, `ip domain-name rivanit.com`, `crypto key generate rsa modulus 1024`, `ip ssh version 2`, vty `login local` |
| `ospf` | `router ospf 1`, `router-id 10.~~.~~.4`, `network 10.~~.0.0 0.0.255.255 area 0`, `ip ospf network point-to-point` on Gi0/1 |
| `default route` / `internet` | `ip route 0.0.0.0 0.0.0.0 10.~~.~~.1` |

With `ssh`, telnet and SSH both log in as `admin` / `pass`.

## 4. CUCM with IP phones (part of TASK2)

```
set up the cucm for pod ~~ with ip phones ~~11 mac cafe.face.baba and ~~22 mac fafa.caca.baba
```

This builds `CUCM-~~`:

- the basic config
- `Fa0/0` at `10.~~.100.8`
- a default route to `10.~~.100.4`
- `telephony-service` (no auto assign, max-ephones, `ip source-address ... port 2000`, `create cnf-files`)
- the notes' 10 `ephone-dn`s: ~~11, ~~22, ... ~~99, ~~98
- one `ephone` (type 8945, `video`) per phone with a MAC. Like the notes, phone 1 gets `button 1:8 2:7 3:6 4:5` and phone 2 gets `button 1:4 2:3 3:2 4:1`
- video calls (`h323` / `call start slow`) and the trusted list for incoming calls
- the VoIP dial-peers to the other pods' CUCMs (11, 12, 21 ... 82). Your own pod is skipped, so calls to your own numbers stay local.

It also builds COREbaba, since the phones plug into it.

You can leave out the phone numbers, and then you get the notes' layout. If you give a number, it goes on that phone's button 1.

Add `analog phones` to the prompt for the notes' `dial-peer voice 1-4 pots` (~~00 to ~~03 on ports 0/0/0 to 0/0/3). Leave it out if the router has no FXS ports.

## Everything at once

```
I want to configure my cisco switches. coretaas will have an ip of 10.~~.1.2 and corebaba is 10.~~.1.4 with ospf, ssh and a default route, cameras at 10.~~.50.6 mac 001a.2b3c.4d06 and 10.~~.50.8 mac 001a.2b3c.4d08, ip phones ~~11 mac cafe.face.baba and ~~22 mac fafa.caca.baba
```

---

## Not supported yet

These parts of the lab notes have no template yet. The builder ignores these prompts and builds only what it recognizes. Each one needs a template first (see "Adding a new lab" in the README).

| Lab notes section | Prompt it would use |
|---|---|
| CUCM OSPF | `cucm with ospf` |
| TASK3: EDGE router (Gi0/0/0, Gi0/0/1, Loopback0) | `configure edge router 10.~~.~~.1, wan 200.0.0.~~, loopback ~~.0.0.1` |
| EDGE OSPF and NAT overload | `edge with ospf and nat overload to 200.0.0.1` |
| Static routes to classmates | `edge static routes to pods 11, 21, 22 ... 82 via 200.0.0.x` |
| IVR auto attendant | `set up the ivr auto attendant on ~~69 hunting ~~00 ~~77 ~~01 ~~33` |
| SIP phones, calling other countries | `sip phones ~~71 and ~~72 with macs ..., sip server 192.168.k.1` |

Windows Server steps (installing DNS and IIS, turning off the firewall, `route add`) run in PowerShell on the PC, not on a Cisco device, so the builder doesn't cover them.

## Tips

- **Give the real IPs and MACs.** Anything the AI makes up that isn't in your prompt is dropped, with a `!` warning.
- **Check what it understood.** The `=== PLAN ===` lines show the pod, the devices and their IPs. Add `--show-raw` to see the AI's raw answer.
- **No Ollama?** `--no-ai` builds the switches (prompts 1 to 3) with the rules alone. Phones need the AI.
- **Did it work?** Add `--check` to test telnet to each device afterwards.
