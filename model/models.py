from dataclasses import dataclass

@dataclass
class TransactionSMS:
    msisdn: str
    message: str
    acct_no: str
    trn_desc: str = ''
    trn_ref_no: str = ''
    bal_before_txn: float = 0.0
    bal_after_txn: float = 0.0
    dr_cr: str = ''
    ac_ccy: str = ''
    txn_date: str = ''
    fcy_amt: float = 0.0
    lcy_amt: float = 0.0
    ac_entry_no: int = 0
    notif_seq: int = 0
