window.CASES = [
 {
  "case_id": "case_01",
  "title": "Clean digital records",
  "source": "ai_run",
  "run": {
   "model": "claude-opus-5-6",
   "run_at": "2026-12-24T20:53:15+00:00",
   "usage": {
    "input_tokens": 9290,
    "output_tokens": 738,
    "attempts": 1,
    "cost_usd": 0.05192,
    "prices_checked": "2026-12-24"
   },
   "score": {
    "expected_rows": 6,
    "found_rows": 6,
    "extra_rows": 0,
    "correct_fields": 36,
    "total_fields": 36,
    "correct_by_field": {
     "medication": 6,
     "dose": 6,
     "frequency": 6,
     "start_date": 6,
     "prescriber": 6,
     "page": 6
    },
    "mistakes": []
   }
  },
  "pages": [
   "pages/case_01-p1.jpg",
   "pages/case_01-p2.jpg",
   "pages/case_01-p3.jpg"
  ],
  "records": [
   {
    "id": "case_01-01",
    "medication": "Lisinopril",
    "dose": "10 mg",
    "frequency": "once daily",
    "start_date": "2026-03-04",
    "prescriber": "Dr. Elena Marlowe",
    "page": 1,
    "status": "active",
    "evidence": "Lisinopril 10 mg once daily 03/04/2026 Dr. Elena Marlowe",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.4847,
      0.5067,
      0.0127
     ]
    ]
   },
   {
    "id": "case_01-02",
    "medication": "Atorvastatin",
    "dose": "40 mg",
    "frequency": "nightly at bedtime",
    "start_date": "2026-03-04",
    "prescriber": "Dr. Elena Marlowe",
    "page": 1,
    "status": "active",
    "evidence": "Atorvastatin 40 mg nightly at bedtime 03/04/2026 Dr. Elena Marlowe",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.5124,
      0.5067,
      0.0127
     ]
    ]
   },
   {
    "id": "case_01-03",
    "medication": "Aspirin",
    "dose": "81 mg",
    "frequency": "once daily",
    "start_date": "2026-03-02",
    "prescriber": "Dr. Owen Castellan",
    "page": 1,
    "status": "active",
    "evidence": "Aspirin 81 mg once daily 03/02/2026 Dr. Owen Castellan",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.5402,
      0.5133,
      0.0127
     ]
    ]
   },
   {
    "id": "case_01-04",
    "medication": "metformin",
    "dose": "500 mg",
    "frequency": "twice daily with meals",
    "start_date": "2026-03-25",
    "prescriber": "Dr. Priya Holloway",
    "page": 2,
    "status": "active",
    "evidence": "Start metformin 500 mg twice daily with meals, beginning 03/25/2026.",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1275,
      0.3194,
      0.4977,
      0.0141
     ]
    ]
   },
   {
    "id": "case_01-05",
    "medication": "Metformin",
    "dose": "500 mg",
    "frequency": "twice daily",
    "start_date": "2026-03-25",
    "prescriber": "Dr. Priya Holloway",
    "page": 3,
    "status": "active",
    "evidence": "Metformin 500 mg twice daily 03/25/2026 Dr. Priya Holloway",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.2271,
      0.5991,
      0.0127
     ]
    ]
   },
   {
    "id": "case_01-06",
    "medication": "Albuterol inhaler",
    "dose": "2 puffs",
    "frequency": "every 4 hours as needed",
    "start_date": null,
    "prescriber": "Dr. Priya Holloway",
    "page": 3,
    "status": "active",
    "evidence": "Albuterol inhaler 2 puffs every 4 hours as needed not recorded Dr. Priya Holloway",
    "note": null,
    "flags": [
     "missing_start_date"
    ],
    "boxes": [
     [
      0.1373,
      0.2549,
      0.5991,
      0.0127
     ]
    ]
   }
  ]
 },
 {
  "case_id": "case_02",
  "title": "Conflicting dose across records",
  "source": "ai_run",
  "run": {
   "model": "claude-opus-5-6",
   "run_at": "2026-12-24T20:53:17+00:00",
   "usage": {
    "input_tokens": 11756,
    "output_tokens": 1195,
    "attempts": 1,
    "cost_usd": 0.070924,
    "prices_checked": "2026-12-24"
   },
   "score": {
    "expected_rows": 10,
    "found_rows": 10,
    "extra_rows": 0,
    "correct_fields": 60,
    "total_fields": 60,
    "correct_by_field": {
     "medication": 10,
     "dose": 10,
     "frequency": 10,
     "start_date": 10,
     "prescriber": 10,
     "page": 10
    },
    "mistakes": []
   }
  },
  "pages": [
   "pages/case_02-p1.jpg",
   "pages/case_02-p2.jpg",
   "pages/case_02-p3.jpg",
   "pages/case_02-p4.jpg"
  ],
  "records": [
   {
    "id": "case_02-01",
    "medication": "metoprolol tartrate",
    "dose": "25 mg",
    "frequency": "twice daily",
    "start_date": "2026-01-12",
    "prescriber": "Dr. Samuel Voss",
    "page": 1,
    "status": "active",
    "evidence": "Start metoprolol tartrate 25 mg twice daily on 01/12/2026.",
    "note": null,
    "flags": [
     "dose_conflict"
    ],
    "boxes": [
     [
      0.1275,
      0.3042,
      0.4105,
      0.0141
     ]
    ]
   },
   {
    "id": "case_02-02",
    "medication": "apixaban",
    "dose": "5 mg",
    "frequency": "twice daily",
    "start_date": "2026-01-12",
    "prescriber": "Dr. Samuel Voss",
    "page": 1,
    "status": "active",
    "evidence": "Start apixaban 5 mg twice daily on 01/12/2026.",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1275,
      0.332,
      0.3351,
      0.0141
     ]
    ]
   },
   {
    "id": "case_02-03",
    "medication": "metoprolol tartrate",
    "dose": "50 mg",
    "frequency": "twice daily",
    "start_date": "2026-01-12",
    "prescriber": "Dr. Samuel Voss",
    "page": 2,
    "status": "active",
    "evidence": "Continues metoprolol tartrate 50 mg twice daily, started 01/12/2026 by Dr. Samuel Voss.",
    "note": null,
    "flags": [
     "dose_conflict"
    ],
    "boxes": [
     [
      0.1275,
      0.2386,
      0.6348,
      0.0141
     ]
    ]
   },
   {
    "id": "case_02-04",
    "medication": "furosemide",
    "dose": "20 mg",
    "frequency": "every morning",
    "start_date": "2026-02-09",
    "prescriber": "Dr. Hannah Quill",
    "page": 2,
    "status": "active",
    "evidence": "Start furosemide 20 mg every morning on 02/09/2026.",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1275,
      0.3194,
      0.3869,
      0.0141
     ]
    ]
   },
   {
    "id": "case_02-05",
    "medication": "Metoprolol tartrate",
    "dose": "25 mg",
    "frequency": "BID",
    "start_date": "2026-01-12",
    "prescriber": "Dr. Samuel Voss",
    "page": 3,
    "status": "active",
    "evidence": "Metoprolol tartrate 25 mg BID 01/12/2026 Dr. Samuel Voss",
    "note": null,
    "flags": [
     "dose_conflict"
    ],
    "boxes": [
     [
      0.1373,
      0.2271,
      0.523,
      0.0127
     ]
    ]
   },
   {
    "id": "case_02-06",
    "medication": "Apixaban",
    "dose": "5 mg",
    "frequency": "BID",
    "start_date": "2026-01-12",
    "prescriber": "Dr. Samuel Voss",
    "page": 3,
    "status": "active",
    "evidence": "Apixaban 5 mg BID 01/12/2026 Dr. Samuel Voss",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.2549,
      0.523,
      0.0127
     ]
    ]
   },
   {
    "id": "case_02-07",
    "medication": "Furosemide",
    "dose": "20 mg",
    "frequency": "every morning",
    "start_date": "2026-02-09",
    "prescriber": "Dr. Hannah Quill",
    "page": 3,
    "status": "active",
    "evidence": "Furosemide 20 mg every morning 02/09/2026 Dr. Hannah Quill",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.2826,
      0.5214,
      0.0127
     ]
    ]
   },
   {
    "id": "case_02-08",
    "medication": "Levothyroxine",
    "dose": "75 mcg",
    "frequency": "once daily",
    "start_date": "2025-11-03",
    "prescriber": "Dr. Hannah Quill",
    "page": 3,
    "status": "active",
    "evidence": "Levothyroxine 75 mcg once daily 11/03/2025 Dr. Hannah Quill",
    "note": null,
    "flags": [],
    "boxes": [
     [
      0.1373,
      0.3104,
      0.5214,
      0.0127
     ]
    ]
   },
   {
    "id": "case_02-09",
    "medication": "Sertraline",
    "dose": "25 mg",
    "frequency": "once daily",
    "start_date": "2026-01-20",
    "prescriber": "Dr. Hannah Quill",
    "page": 4,
    "status": "stopped",
    "evidence": "Sertraline 25 mg once daily was started 01/20/2026 by Dr. Hannah Quill and stopped on 02/16/2026.",
    "note": null,
    "flags": [
     "dose_changed"
    ],
    "boxes": [
     [
      0.1275,
      0.2386,
      0.723,
      0.0141
     ]
    ]
   },
   {
    "id": "case_02-10",
    "medication": "sertraline",
    "dose": "50 mg",
    "frequency": "once daily",
    "start_date": "2026-02-17",
    "prescriber": "Dr. Hannah Quill",
    "page": 4,
    "status": "active",
    "evidence": "Increase to sertraline 50 mg once daily, starting 02/17/2026.",
    "note": null,
    "flags": [
     "dose_changed"
    ],
    "boxes": [
     [
      0.2936,
      0.3042,
      0.4296,
      0.0141
     ]
    ]
   }
  ]
 },
 {
  "case_id": "case_03",
  "title": "Messy scan with a hidden dose",
  "source": "ai_run",
  "run": {
   "model": "claude-opus-5-6",
   "run_at": "2026-12-24T20:53:15+00:00",
   "usage": {
    "input_tokens": 8448,
    "output_tokens": 723,
    "attempts": 1,
    "cost_usd": 0.048252,
    "prices_checked": "2026-12-24"
   },
   "score": {
    "expected_rows": 6,
    "found_rows": 6,
    "extra_rows": 0,
    "correct_fields": 36,
    "total_fields": 36,
    "correct_by_field": {
     "medication": 6,
     "dose": 6,
     "frequency": 6,
     "start_date": 6,
     "prescriber": 6,
     "page": 6
    },
    "mistakes": []
   }
  },
  "pages": [
   "pages/case_03-p1.jpg",
   "pages/case_03-p2.jpg",
   "pages/case_03-p3.jpg"
  ],
  "records": [
   {
    "id": "case_03-01",
    "medication": "Gabapentin",
    "dose": "300 mg",
    "frequency": "three times daily",
    "start_date": "2026-04-06",
    "prescriber": "Dr. Lucas Fernbrook",
    "page": 1,
    "status": "active",
    "evidence": "Gabapentin 300 mg three times daily",
    "note": null,
    "flags": [
     "scanned_page"
    ],
    "boxes": []
   },
   {
    "id": "case_03-02",
    "medication": "Ibuprofen",
    "dose": "600 mg",
    "frequency": "every 8 hours as needed",
    "start_date": "2026-04-06",
    "prescriber": "Dr. Lucas Fernbrook",
    "page": 1,
    "status": "active",
    "evidence": "Ibuprofen 600 mg every 8 hours as needed",
    "note": null,
    "flags": [
     "scanned_page"
    ],
    "boxes": []
   },
   {
    "id": "case_03-03",
    "medication": "Amlodipine",
    "dose": "5 mg",
    "frequency": "QD",
    "start_date": "2026-04-13",
    "prescriber": "Dr. Nadia Abernale",
    "page": 2,
    "status": "active",
    "evidence": "Amlodipine 5 mg QD start 4/13/26",
    "note": null,
    "flags": [
     "scanned_page"
    ],
    "boxes": []
   },
   {
    "id": "case_03-04",
    "medication": "Prednisone",
    "dose": null,
    "frequency": "daily",
    "start_date": "2026-04-13",
    "prescriber": "Dr. Nadia Abernale",
    "page": 2,
    "status": "active",
    "evidence": "daily start 4/13/26",
    "note": "Dose is covered by a dark blot between 'Prednisone' and 'daily'; any text under it is unreadable.",
    "flags": [
     "missing_dose",
     "hard_to_read",
     "scanned_page"
    ],
    "boxes": []
   },
   {
    "id": "case_03-05",
    "medication": "GABAPENTIN",
    "dose": "300 mg",
    "frequency": "TID",
    "start_date": "2026-04-06",
    "prescriber": "Dr. Lucas Fernbrook",
    "page": 3,
    "status": "active",
    "evidence": "GABAPENTIN 300 mg TID Start 04/06/2026 Dr. Lucas Fernbrook",
    "note": null,
    "flags": [
     "scanned_page"
    ],
    "boxes": []
   },
   {
    "id": "case_03-06",
    "medication": "OMEPRAZOLE",
    "dose": "20 mg",
    "frequency": "once daily",
    "start_date": "2026-04-07",
    "prescriber": "Dr. Lucas Fernbrook",
    "page": 3,
    "status": "active",
    "evidence": "OMEPRAZOLE 20 mg once daily Start 04/07/2026 Dr. Lucas Fernbrook",
    "note": null,
    "flags": [
     "scanned_page"
    ],
    "boxes": []
   }
  ]
 }
];
