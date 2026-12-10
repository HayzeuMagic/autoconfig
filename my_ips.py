# =====================================================================
#  TEACH THE AI YOUR IPs
#
#  1. Type the IP address of each device between the quotes " ".
#  2. Save the file (Ctrl+S).
#  3. In cmd run:   python my_ips.py
#
#  The AI reads your IPs and SecureCRT types the configs into your devices.
# =====================================================================

COREtaas = ""      # core switch (VLAN 1)
COREbaba = ""      # core switch (VLAN 1)

CAMERA_Fa0_6 = ""  # IP camera on COREbaba port Fa0/6 (camera VLAN 50)
CAMERA_Fa0_8 = ""  # IP camera on COREbaba port Fa0/8 (camera VLAN 50)

CUCM = ""          # Call Manager (voice VLAN 100)
PHONE_Fa0_5 = ""   # Phone on COREBABA port Fa0/5  (voice VLAN 100)
PHONE_Fa0_7 = ""   # Phone on COREBABA port Fa0/7  (voice VLAN 100)



# ---------------- don't change anything below this line ----------------
if __name__ == "__main__":
    import builder
    builder.run_my_ips(COREtaas, COREbaba, CAMERA_Fa0_6, CAMERA_Fa0_8, PHONE_Fa0_5, PHONE_Fa0_7, CUCM)
