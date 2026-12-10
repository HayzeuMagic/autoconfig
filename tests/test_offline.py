"""Offline tests: no switches, no Ollama. A fake Netmiko plays COREbaba and CUCM.

Run from the autoconfig folder:   python tests\\test_offline.py

Uses pod 99 and deletes out\\pod99 afterwards, so your own out\\podN folders are not touched.
"""
import builtins
import json
import shutil
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import builder  # noqa: E402

POD = 99
OUT = builder.HERE / "out" / f"pod{POD}"
PLAN = OUT / "plan.json"
STEP1 = (f"I want to configure my cisco switches with ssh. coretaas will have an ip of 10.{POD}.1.2 "
         f"and corebaba is 10.{POD}.1.4, with ip cameras at 10.{POD}.50.6 on Fa0/6 and 10.{POD}.50.8 "
         f"on Fa0/8, and the cucm is 10.{POD}.100.8 with ip phones on Fa0/5 and Fa0/7")

CAM_TABLE = f"""Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
  50    001a.2b3c.4d06    DYNAMIC     Fa0/6
  50    001a.2b3c.4d08    DYNAMIC     Fa0/8
  50    aaaa.bbbb.cccc    DYNAMIC     Po1
"""
OLD_CAM_TABLE = """Destination Address  Address Type  VLAN  Destination Port
-------------------  ------------  ----  --------------------
001a.2b3c.4d06       Dynamic         50  FastEthernet0/6
"""
VOICE_TABLE = """Vlan    Mac Address       Type        Ports
 100    cafe.face.baba    DYNAMIC     Fa0/5
 100    fafa.caca.baba    DYNAMIC     Fa0/7
 100    1234.5678.9abc    DYNAMIC     Po1
"""
CDP = f"""Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SEPCAFEFACEBABA  Fas 0/5           163          H P M     IP Phone  Port 1
COREtaas-{POD}      Fas 0/10          150          S I       WS-C3560  Fas 0/10
"""
BINDINGS = f"10.{POD}.50.101    0100.1a2b.3c4d.06    Mar 02 1993 12:00 AM    Automatic\n"

conns = []


class FakeConn:
    """Stands in for netmiko.ConnectHandler. Records the login and everything sent."""
    def __init__(self, **kw):
        self.kw, self.sent = kw, []
        conns.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass

    def enable(self):
        pass

    def send_command(self, cmd):
        self.sent.append(cmd)
        if "vlan 50" in cmd:
            return CAM_TABLE
        if "vlan 100" in cmd:
            return VOICE_TABLE
        if cmd == "show cdp neighbors":
            return CDP
        if cmd == "show ip dhcp binding":
            return BINDINGS
        return ""

    def send_config_set(self, lines, **kw):
        self.sent.extend(lines)
        return ""

    def save_config(self):
        self.sent.append("SAVE")


def run(*argv):
    sys.argv = ["builder.py", *argv]
    builder.main()


def test_parsers():
    assert builder.parse_mac_table(CAM_TABLE) == {"Fa0/6": ["001a.2b3c.4d06"], "Fa0/8": ["001a.2b3c.4d08"]}
    assert builder.parse_mac_table(OLD_CAM_TABLE) == {"Fa0/6": ["001a.2b3c.4d06"]}
    assert builder.parse_mac_table(VOICE_TABLE, "100")["Fa0/7"] == ["fafa.caca.baba"]
    assert builder.parse_cdp(CDP) == {"Fa0/5": ["cafe.face.baba"]}


def test_my_ips_template_builds_step1_prompt():
    s = builder.ips_sentence(f"10.{POD}.1.2", f"10.{POD}.1.4", f"10.{POD}.50.6", f"10.{POD}.50.8",
                             f"10.{POD}.100.8")
    assert s == STEP1, s
    assert builder.ips_sentence() == ""
    assert builder.ips_sentence(coretaas=f"10.{POD}.1.2").endswith(f"coretaas will have an ip of 10.{POD}.1.2")
    try:
        builder.run_my_ips("10.99.1", "", "", "", "")
        assert False, "a bad IP should stop it"
    except SystemExit as e:
        assert "COREtaas" in str(e.code), e.code


def test_step1_sets_ips_without_macs():
    run(STEP1, "--no-ai", "--quiet")
    p = json.loads(PLAN.read_text())
    assert p["devices"] == ["coretaas", "corebaba", "cucm"]
    assert p["device_ips"] == {"coretaas": f"10.{POD}.1.2", "corebaba": f"10.{POD}.1.4",
                               "cucm": f"10.{POD}.100.8"}
    assert [c["ip"] for c in p["cameras"]] == [f"10.{POD}.50.6", f"10.{POD}.50.8"]
    baba = (OUT / f"COREbaba-{POD}.txt").read_text()
    cucm = (OUT / f"CUCM-{POD}.txt").read_text()
    assert "crypto key" in baba and "crypto key" not in cucm        # SSH on the switches only
    assert "no MAC given" in baba and "mac-address" not in cucm    # MACs come in step 2
    assert "name IPCCTVLAN" in baba and "  shutdown\n  no shutdown" in baba
    assert cucm.count("\n ephone-dn ") == 10 and f"dial-peer voice {POD} " not in cucm


def test_step2_learns_and_pushes():
    conns.clear()
    run("--plan", str(PLAN), "--learn-macs", "--quiet")
    learn, baba, cucm = conns
    assert learn.kw["host"] == f"10.{POD}.1.4" and learn.kw["username"] == "admin"
    assert f"clear ip dhcp binding 10.{POD}.50.101" in baba.sent
    assert "client-identifier 0100.1a2b.3c4d.06" in baba.sent
    assert "client-identifier 0100.1a2b.3c4d.08" in baba.sent and baba.sent[-1] == "SAVE"
    assert cucm.kw["host"] == f"10.{POD}.100.8" and cucm.kw["password"] == "pass"
    assert cucm.sent == ["ephone 1", "mac-address cafe.face.baba", "type 8945", "button 1:8 2:7 3:6 4:5",
                         "video", "ephone 2", "mac-address fafa.caca.baba", "type 8945",
                         "button 1:4 2:3 3:2 4:1", "video", "telephony-service", "create cnf-files",
                         "exit", "SAVE"]


def test_saved_plan_keeps_learned_macs():
    conns.clear()
    run("--plan", str(PLAN), "--quiet")
    assert not conns
    assert (OUT / f"CUCM-{POD}.txt").read_text().count("mac-address") == 2
    assert (OUT / f"COREbaba-{POD}.txt").read_text().count("client-identifier 01") == 2


def test_cameras_only_does_not_wait_for_phones():
    shutil.rmtree(OUT, ignore_errors=True)
    conns.clear()
    run(f"configure corebaba 10.{POD}.1.4", "--no-ai", "--quiet", "--learn-macs")
    assert len(conns) == 2  # read COREbaba, push to COREbaba, nothing to CUCM
    assert "show cdp neighbors" not in conns[0].sent


def main():
    fake = types.ModuleType("netmiko")
    fake.ConnectHandler = FakeConn
    sys.modules["netmiko"] = fake
    builtins.input = lambda *a: "yes"
    shutil.rmtree(OUT, ignore_errors=True)
    tests = [test_parsers, test_my_ips_template_builds_step1_prompt, test_step1_sets_ips_without_macs, test_step2_learns_and_pushes,
             test_saved_plan_keeps_learned_macs, test_cameras_only_does_not_wait_for_phones]
    failed = 0
    try:
        for t in tests:
            try:
                t()
                result = "ok"
            except AssertionError as e:
                failed += 1
                result = f"FAILED {e}"
            print(f"### {t.__name__}: {result}", file=sys.stderr)
    finally:
        shutil.rmtree(OUT, ignore_errors=True)
    print(f"### {len(tests) - failed}/{len(tests)} passed", file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
