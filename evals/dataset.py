"""Snapshot of the LangSmith golden dataset, kept under version control.

LangSmith is the source of truth; this file mirrors it so the dataset can be
reviewed in git and rebuilt from scratch. Regenerate after editing in the UI.
"""

from langsmith import Client

from src.config import DATASET_NAME, DESCRIPTION

examples = [
  {
    "inputs": {
      "request": "https://www.amazon.es/ref=nav_logo",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_001"
    }
  },
  {
    "inputs": {
      "request": "https://www.temu.com/?_x_ns_irclickid=xqCR4oRKBxyZTPOyPbX%3AByJDUkr0KUW0t0Ndzg0&_x_ads_account=18350&_x_ads_id=1580294&_x_ns_iradname=Online%20Tracking%20Link&_x_ns_iradsize=&_x_ns_prodsku=&_x_ns_irmptype=mediapartner&_x_ns_sharedid=firefox&_x_ns_ts=1787149216980&_x_ns_randint=9372517&_x_ns_adtype=ONLINE_TRACKING_LINK&_p_rfs=1&irgwc=1&afsrc=1&_x_ns_irmpgroupname=%22Admarketplace%22%2C%22ld%22&_x_ads_channel=impact&_x_ns_mp_value2=&_x_ns_mp_value3=&_x_ns_irmpname=Firefox%20Browser%20-%20adMarketplace&_x_ns_irpid=2626476&_bg_fs=1&_p_jump_id=1202&_x_vst_scene=adg&scene=adg_alliance_exp&_p_adg_gwid=4e63a3d1f25944f7b205103cd9d24071",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_002"
    }
  },
  {
    "inputs": {
      "request": "http://132.243.200.43/nullnet_bin_dir/nullnet_load.arm5",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_003"
    }
  },
  {
    "inputs": {
      "request": "http://115.49.73.173:58794/i",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_004"
    }
  },
  {
    "inputs": {
      "request": "https://secure.eicar.org/eicar.com",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_005"
    }
  },
  {
    "inputs": {
      "request": "http://neverssl.com/",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_006"
    }
  },
  {
    "inputs": {
      "request": "https://raw.githubusercontent.com/",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_007"
    }
  },
  {
    "inputs": {
      "request": "http://avsvmcloud.com/",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_008"
    }
  },
  {
    "inputs": {
      "request": "http://iuqerfsodp9ifjaposdfjhgosurijfaewrwergwea.com/",
      "request_type": "url"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_009"
    }
  },
  {
    "inputs": {
      "request": "8.8.8.8",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_010"
    }
  },
  {
    "inputs": {
      "request": "1.1.1.1",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_011"
    }
  },
  {
    "inputs": {
      "request": "168.63.129.16",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_012"
    }
  },
  {
    "inputs": {
      "request": "104.16.132.229",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_013"
    }
  },
  {
    "inputs": {
      "request": "162.142.125.14",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_014"
    }
  },
  {
    "inputs": {
      "request": "80.82.77.139",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_015"
    }
  },
  {
    "inputs": {
      "request": "185.220.101.34",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_016"
    }
  },
  {
    "inputs": {
      "request": "132.243.200.43",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_017"
    }
  },
  {
    "inputs": {
      "request": "115.49.73.173",
      "request_type": "ip"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_018"
    }
  },
  {
    "inputs": {
      "request": "275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_019"
    }
  },
  {
    "inputs": {
      "request": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Legitimate",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_020"
    }
  },
  {
    "inputs": {
      "request": "44d88612fea8a8f36de82e1278abb02f",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_021"
    }
  },
  {
    "inputs": {
      "request": "ed01ebfbc9eb5bbea545af4d01bf5f1071661840480439c6e5babe8e080e41aa",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_022"
    }
  },
  {
    "inputs": {
      "request": "027cc450ef5f8c5f653329641ec1fed91f694e0d229928963b30f6b0d7d3a745",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_023"
    }
  },
  {
    "inputs": {
      "request": "630325cac09ac3fab908f903e3b00d0dadd5fdaa0875ed8496fcbb97a558d0da",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_024"
    }
  },
  {
    "inputs": {
      "request": "32519b85c0b422e4656de6e6c41878e95fd95026267daab4215ee59c107d6c77",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_025"
    }
  },
  {
    "inputs": {
      "request": "6f7840c77f99049d788155c1351e1560b62b8ad18ad0e9adda8218b9f432f0a9",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_026"
    }
  },
  {
    "inputs": {
      "request": "61c0810a23580cf492a6ba4f7654566108331e7a4134c968c2d6a05261b2d8a1",
      "request_type": "hash"
    },
    "outputs": {
      "expected_tools": [
        "virus_total_checker",
        "tavily_search"
      ],
      "alert_classification": "Malicious",
    },
    "metadata": {
      "source": "manually_created",
      "case_id": "case_027"
    }
  }
]

if __name__ == "__main__":
    client = Client()

    # create_dataset raises on an existing name, and re-seeding one would
    # duplicate every example. Fail loudly instead of doing either silently.
    if client.has_dataset(dataset_name=DATASET_NAME):
        raise SystemExit(
            f"El dataset '{DATASET_NAME}' ya existe en LangSmith ("
            f"{len(list(client.list_examples(dataset_name=DATASET_NAME)))} casos). "
            "Bórralo o cambia DATASET_NAME en src/config.py antes de sembrar."
        )

    dataset = client.create_dataset(dataset_name=DATASET_NAME, description=DESCRIPTION)
    client.create_examples(dataset_id=dataset.id, examples=examples)
    print(f"Sembrados {len(examples)} casos en '{DATASET_NAME}'.")
