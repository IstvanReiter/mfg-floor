import json
import random
from datetime import datetime

NUM_LINES = 10
RACKS_PER_LINE = 30
TOTAL_U = 42

STATUS_WEIGHTS = [
    ("RUNNING", 45),
    ("PASS", 30),
    ("IDLE", 12),
    ("WARNING", 8),
    ("FAIL", 5),
]

TEST_STAGES = {
    "RUNNING": ["Burn-In 48h", "PCIe Gen5 Stress", "Memory MemTest", "Thermal Ramp", "Network Loopback"],
    "PASS": ["Final QA Passed"],
    "IDLE": ["Queued for Pre-Check", "Awaiting Firmware"],
    "WARNING": ["Thermal Throttling", "Fan RPM Degradation", "PSU Load Imbalance"],
    "FAIL": ["Diag Halted"],
}

ERROR_CODES = [
    "ERR_PCIE_GEN5_TIMEOUT",
    "ERR_DIMM_CH_B2_ECC",
    "ERR_PSU_12V_RAIL_DROP",
    "ERR_BMC_HEARTBEAT_LOST",
    "ERR_NVME_LINK_DOWN",
]


def pick_status():
    statuses, weights = zip(*STATUS_WEIGHTS)
    return random.choices(statuses, weights=weights, k=1)[0]


def generate_files():
    racks = []
    units = []
    node_counter = 10001

    for line in range(1, NUM_LINES + 1):
        # Odd lines face right, even lines face left -> creates 5 face-to-face corridors
        facing = "right" if line % 2 == 1 else "left"

        for pos in range(1, RACKS_PER_LINE + 1):
            rack_id = f"RACK-L{line:02d}-R{pos:02d}"
            rack_loc = f"Line {line} - Pos {pos}"

            racks.append({
                "rack_id": rack_id,
                "line": line,
                "rack_pos": pos,
                "facing": facing,
                "total_u": TOTAL_U
            })

            # Populate rack from U02 up to U40 with realistic gaps
            current_u = 2
            while current_u <= 38:
                u_height = random.choice([1, 2, 2, 4])
                if current_u + u_height - 1 > TOTAL_U:
                    break

                # ~75% slot occupancy
                if random.random() < 0.75:
                    status = pick_status()
                    temp_c = (
                        random.randint(58, 74) if status in ("FAIL", "WARNING")
                        else random.randint(32, 52) if status == "RUNNING"
                        else random.randint(22, 30)
                    )

                    units.append({
                        "rack_id": rack_id,
                        "rack_location": rack_loc,
                        "node_id": f"NODE-{node_counter}",
                        "node_location": {
                            "u_start": current_u,
                            "u_height": u_height
                        },
                        "node_status": status,
                        "test_step": random.choice(TEST_STAGES[status]),
                        "temp_c": temp_c,
                        "error": random.choice(ERROR_CODES) if status == "FAIL" else None
                    })
                    node_counter += 1

                current_u += u_height + random.choice([0, 1])

    with open("floor_layout.json", "w", encoding="utf-8") as f:
        json.dump({
            "floor_name": "MFG 300-Rack Production Test Hall",
            "racks": racks
        }, f, indent=2)

    with open("unit_status.json", "w", encoding="utf-8") as f:
        json.dump({
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "units": units
        }, f, indent=2)

    print(f"Generated {len(racks)} racks in floor_layout.json")
    print(f"Generated {len(units)} active U-nodes in unit_status.json")


if __name__ == "__main__":
    generate_files()
