# autoconfig

Sets up **COREtaas**, **COREbaba**, the **IP phones** (CUCM) and the **IP cameras** for your pod.

> **First:** copy the commands on this page into Notepad. Press **Ctrl+H**, replace `~~` with your pod number (for example `81`), and click **Replace All**. Then copy them from Notepad.

---

## Setup (only once)

1. Install [Python 3](https://www.python.org/downloads/) (tick **Add python.exe to PATH**), [Ollama](https://ollama.com/download) and SecureCRT.
2. Open cmd and run:

```
cd Desktop
git clone https://github.com/HayzeuMagic/autoconfig.git
cd autoconfig
python -m pip install -r requirements.txt
ollama pull qwen2.5-coder:7b
```

---

## Step 1: Set the IPs

Unplug the cameras and phones. Plug the console cable into **COREtaas**. Then run:

```
python builder.py "I want to configure my cisco switches with ssh. coretaas will have an ip of 10.~~.1.2 and corebaba is 10.~~.1.4, with ip cameras at 10.~~.50.6 on Fa0/6 and 10.~~.50.8 on Fa0/8, and the cucm is 10.~~.100.8 with ip phones on Fa0/5 and Fa0/7" --securecrt
```

- Press **Enter** at the COM port question.
- SecureCRT types COREtaas. When it asks, move the cable to **COREbaba**, then click **Yes**.
- When it asks again, move the cable to **CUCM**, then click **Yes**.
- Each device should end with `no errors`.

---

## Step 2: Plug everything into COREbaba

| COREbaba port | Plug in |
|---|---|
| Fa0/1 | your PC |
| Fa0/5 | phone 5 |
| Fa0/6 | camera 6 |
| Fa0/7 | phone 7 |
| Fa0/8 | camera 8 |

Wait **2 minutes**. Then check that both of these reply:

```
ping 10.~~.1.4
ping 10.~~.100.8
```

---

## Step 3: Learn the MAC addresses

```
python builder.py --plan out\pod~~\plan.json --learn-macs
```

- It finds the cameras' and phones' MAC addresses by itself.
- Type `yes` for COREbaba (cameras), then `yes` for CUCM (phones).
- `Nothing seen yet on ...` means that device isn't ready. Check its cable and power, wait, then press **Enter**. Or type `skip` and run the same command again later.

---

## Step 4: Test it

| Test | How |
|---|---|
| Camera 6 | Browser: `http://10.~~.50.6:8080` |
| Camera 8 | Browser: `http://10.~~.50.8:8080` |
| Phone 5 calls phone 7 | On phone 5, dial `~~44` |
| Phone 7 calls phone 5 | On phone 7, dial `~~88` |
| Phone cameras | Video turns on during the call |

**Logins:**
- Console and enable password: `pass`
- Telnet to the switches: username `admin`, password `pass`

---

## Problems

| Problem | Fix |
|---|---|
| Wrong COM port | Check **Device Manager > Ports (COM & LPT)**, then add `--com COM3` to the Step 1 command |
| `Can't reach Ollama` | Open the Ollama app, then run Step 1 again |
| `wrong password` in the summary | The device has an old config. Start over (below) |
| `ping` doesn't reply | Your PC must be on COREbaba Fa0/1. Run `ipconfig`: you should have a `10.~~.1.x` address |
| `Nothing seen yet on ...` | On COREbaba run `show interfaces status`. `notconnect` = check the cable and power |
| Camera page doesn't open | Try `http://10.~~.50.6` without `:8080`. On COREbaba, `show ip dhcp binding` should list `.6` and `.8` |
| `% Invalid input` on `encapsulation dot1q` | Normal on a 2960, ignore it |

**Start over:** on each switch, type the commands below, then do Step 1 again. On CUCM, type only `write erase` and `reload`.

```
enable
write erase
delete flash:vlan.dat
reload
```

Press Enter to confirm. Answer `no` if it asks to save.
