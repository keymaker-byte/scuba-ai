// The index of every dive site's coordinates, read by map.html. A new site file
// needs an entry here too: { slug, name, region, type ("shore" or "boat"), file,
// site: { lat, lon }, parking: { lat, lon } or null, entry: { lat, lon } or null }.
// `site` is the dive site's own coordinate from the file's Coordinates row, never
// the entry or the parking. `parking` and `entry` come from the file's own Parking
// coordinates and Entry point coordinates rows; both are shore-only, null for a
// boat-only site.
// A site's `region` is only a lookup key into `regions` below, never a path or a
// label to derive from; a new region folder needs an entry here too, keyed by its
// folder slug, giving its display name and the full path to its own steering file.
window.MAP_DATA = {
  "regions": {
    "bonaire": {
      "name": "Bonaire",
      "file": "regions/bonaire/bonaire.md"
    },
    "puget-sound": {
      "name": "Puget Sound",
      "file": "regions/puget-sound/puget-sound.md"
    },
    "san-juan-islands": {
      "name": "San Juan Islands",
      "file": "regions/san-juan-islands/san-juan-islands.md"
    },
    "strait-of-juan-de-fuca": {
      "name": "Strait of Juan de Fuca",
      "file": "regions/strait-of-juan-de-fuca/strait-of-juan-de-fuca.md"
    },
    "washington-state-lakes": {
      "name": "Washington State Lakes",
      "file": "regions/washington-state-lakes/washington-state-lakes.md"
    }
  },
  "sites": [
    {
      "slug": "16-1000-steps",
      "name": "16. 1000 Steps",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/16-1000-steps.md",
      "site": {
        "lat": 12.210105,
        "lon": -68.322628
      },
      "entry": {
        "lat": 12.210819,
        "lon": -68.321801
      },
      "parking": {
        "lat": 12.210771,
        "lon": -68.321427
      }
    },
    {
      "slug": "35-18th-palm",
      "name": "35. 18th Palm",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/35-18th-palm.md",
      "site": {
        "lat": 12.138517,
        "lon": -68.277052
      },
      "entry": {
        "lat": 12.138323,
        "lon": -68.276306
      },
      "parking": {
        "lat": 12.139089,
        "lon": -68.275807
      }
    },
    {
      "slug": "45-alice-in-wonderland",
      "name": "45. Alice in Wonderland",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/45-alice-in-wonderland.md",
      "site": {
        "lat": 12.099448,
        "lon": -68.286654
      },
      "entry": {
        "lat": 12.099763,
        "lon": -68.285356
      },
      "parking": {
        "lat": 12.099821,
        "lon": -68.285238
      }
    },
    {
      "slug": "23-andrea-i",
      "name": "23. Andrea I",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/23-andrea-i.md",
      "site": {
        "lat": 12.188304,
        "lon": -68.297389
      },
      "entry": {
        "lat": 12.188403,
        "lon": -68.296632
      },
      "parking": {
        "lat": 12.188068,
        "lon": -68.296546
      }
    },
    {
      "slug": "22-andrea-ii",
      "name": "22. Andrea II",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/22-andrea-ii.md",
      "site": {
        "lat": 12.19123,
        "lon": -68.298687
      },
      "entry": {
        "lat": 12.191665,
        "lon": -68.297882
      },
      "parking": {
        "lat": 12.191581,
        "lon": -68.297662
      }
    },
    {
      "slug": "44-angel-city",
      "name": "44. Angel City",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/44-angel-city.md",
      "site": {
        "lat": 12.102643,
        "lon": -68.288215
      },
      "entry": {
        "lat": 12.103335,
        "lon": -68.287277
      },
      "parking": {
        "lat": 12.10338,
        "lon": -68.28722
      }
    },
    {
      "slug": "46-aquarius",
      "name": "46. Aquarius",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/46-aquarius.md",
      "site": {
        "lat": 12.098116,
        "lon": -68.286252
      },
      "entry": {
        "lat": 12.098373,
        "lon": -68.284879
      },
      "parking": {
        "lat": 12.09841,
        "lon": -68.284777
      }
    },
    {
      "slug": "57-atlantis",
      "name": "57. Atlantis",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/57-atlantis.md",
      "site": {
        "lat": 12.043843,
        "lon": -68.267795
      },
      "entry": {
        "lat": 12.044189,
        "lon": -68.266715
      },
      "parking": {
        "lat": 12.044341,
        "lon": -68.266361
      }
    },
    {
      "slug": "38-bachelors-beach",
      "name": "38. Bachelor's Beach",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/38-bachelors-beach.md",
      "site": {
        "lat": 12.125972,
        "lon": -68.288264
      },
      "entry": {
        "lat": 12.1255,
        "lon": -68.287336
      },
      "parking": {
        "lat": 12.125443,
        "lon": -68.287218
      }
    },
    {
      "slug": "30-baris-reef",
      "name": "30. Bari's Reef",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/30-baris-reef.md",
      "site": {
        "lat": 12.167156,
        "lon": -68.287856
      },
      "entry": {
        "lat": 12.167271,
        "lon": -68.287153
      },
      "parking": {
        "lat": 12.16737,
        "lon": -68.28603
      }
    },
    {
      "slug": "21-barkadera",
      "name": "21. Barkadera",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/21-barkadera.md",
      "site": {
        "lat": 12.197542,
        "lon": -68.304702
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "04-bise-morto",
      "name": "4. Bise Morto",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/04-bise-morto.md",
      "site": {
        "lat": 12.279854,
        "lon": -68.415068
      },
      "entry": {
        "lat": 12.279661,
        "lon": -68.414086
      },
      "parking": {
        "lat": 12.279677,
        "lon": -68.414
      }
    },
    {
      "slug": "12-bloodlet",
      "name": "12. Bloodlet",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/12-bloodlet.md",
      "site": {
        "lat": 12.2155,
        "lon": -68.3418
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "01-boka-bartol",
      "name": "1. Boka Bartol",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/01-boka-bartol.md",
      "site": {
        "lat": 12.304343,
        "lon": -68.399822
      },
      "entry": {
        "lat": 12.303201,
        "lon": -68.398433
      },
      "parking": {
        "lat": 12.303096,
        "lon": -68.398304
      }
    },
    {
      "slug": "06-boka-slagbaai-n",
      "name": "6. Boka Slagbaai N",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/06-boka-slagbaai-n.md",
      "site": {
        "lat": 12.265587,
        "lon": -68.414826
      },
      "entry": {
        "lat": 12.264879,
        "lon": -68.413619
      },
      "parking": {
        "lat": 12.264696,
        "lon": -68.413442
      }
    },
    {
      "slug": "06a-boka-slagbaai-s",
      "name": "6a. Boka Slagbaai S",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/06a-boka-slagbaai-s.md",
      "site": {
        "lat": 12.264764,
        "lon": -68.415347
      },
      "entry": {
        "lat": 12.264486,
        "lon": -68.413711
      },
      "parking": {
        "lat": 12.264696,
        "lon": -68.413442
      }
    },
    {
      "slug": "15-bon-bini-na-kas",
      "name": "15. Bon Bini na Kas",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/15-bon-bini-na-kas.md",
      "site": {
        "lat": 12.211095,
        "lon": -68.327949
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "g-bonaventure",
      "name": "G. Bonaventure",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/g-bonaventure.md",
      "site": {
        "lat": 12.145025,
        "lon": -68.304348
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "29-buddys-reef",
      "name": "29. Buddy's Reef",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/29-buddys-reef.md",
      "site": {
        "lat": 12.170465,
        "lon": -68.288945
      },
      "entry": {
        "lat": 12.17075,
        "lon": -68.28843
      },
      "parking": {
        "lat": 12.171482,
        "lon": -68.287738
      }
    },
    {
      "slug": "63-cai",
      "name": "63. Cai",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/63-cai.md",
      "site": {
        "lat": 12.101903,
        "lon": -68.221643
      },
      "entry": {
        "lat": 12.102627,
        "lon": -68.221675
      },
      "parking": {
        "lat": 12.102942,
        "lon": -68.222018
      }
    },
    {
      "slug": "34-calabas-reef",
      "name": "34. Calabas Reef",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/34-calabas-reef.md",
      "site": {
        "lat": 12.144853,
        "lon": -68.277041
      },
      "entry": {
        "lat": 12.144905,
        "lon": -68.276419
      },
      "parking": {
        "lat": 12.145309,
        "lon": -68.276054
      }
    },
    {
      "slug": "k-capt-dons-reef",
      "name": "K. Capt. Don's Reef",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/k-capt-dons-reef.md",
      "site": {
        "lat": 12.149714,
        "lon": -68.317387
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "08-carels-vision",
      "name": "8. Carel's Vision",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/08-carels-vision.md",
      "site": {
        "lat": 12.230752,
        "lon": -68.412943
      },
      "entry": {
        "lat": 12.231072,
        "lon": -68.412294
      },
      "parking": {
        "lat": 12.230914,
        "lon": -68.412174
      }
    },
    {
      "slug": "v-carls-hill",
      "name": "V. Carl's Hill",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/v-carls-hill.md",
      "site": {
        "lat": 12.164649,
        "lon": -68.32288
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "u-ch-annex",
      "name": "U. Carl's Hill Annex (Yellowman's Reef)",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/u-ch-annex.md",
      "site": {
        "lat": 12.163097,
        "lon": -68.324103
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "39-chez-hines",
      "name": "39. Chez Hines",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/39-chez-hines.md",
      "site": {
        "lat": 12.119018,
        "lon": -68.293397
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "26-cliff",
      "name": "26. Cliff",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/26-cliff.md",
      "site": {
        "lat": 12.173936,
        "lon": -68.290704
      },
      "entry": {
        "lat": 12.174198,
        "lon": -68.290179
      },
      "parking": {
        "lat": 12.174476,
        "lon": -68.2899
      }
    },
    {
      "slug": "37-corporal-meiss",
      "name": "37. Corporal Meiss",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/37-corporal-meiss.md",
      "site": {
        "lat": 12.131925,
        "lon": -68.284508
      },
      "entry": {
        "lat": 12.131406,
        "lon": -68.283886
      },
      "parking": {
        "lat": 12.131264,
        "lon": -68.283725
      }
    },
    {
      "slug": "14-country-garden",
      "name": "14. Country Garden (Mushroom City)",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/14-country-garden.md",
      "site": {
        "lat": 12.213498,
        "lon": -68.334488
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "b-ebos-reef",
      "name": "B. Ebo's Reef",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/b-ebos-reef.md",
      "site": {
        "lat": 12.165383,
        "lon": -68.2964
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "w-ebos-special",
      "name": "W. Ebo's Special",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/w-ebos-special.md",
      "site": {
        "lat": 12.165887,
        "lon": -68.319308
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "n-forest",
      "name": "N. Forest",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/n-forest.md",
      "site": {
        "lat": 12.14903,
        "lon": -68.32651
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "31-front-porch",
      "name": "31. Front Porch",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/31-front-porch.md",
      "site": {
        "lat": 12.164235,
        "lon": -68.28777
      },
      "entry": {
        "lat": 12.164487,
        "lon": -68.287164
      },
      "parking": {
        "lat": 12.164754,
        "lon": -68.286692
      }
    },
    {
      "slug": "m-hands-off",
      "name": "M. Hands Off",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/m-hands-off.md",
      "site": {
        "lat": 12.149892,
        "lon": -68.323481
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "43-hilma-hooker",
      "name": "43. Hilma Hooker",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/43-hilma-hooker.md",
      "site": {
        "lat": 12.103923,
        "lon": -68.289095
      },
      "entry": {
        "lat": 12.10451,
        "lon": -68.288146
      },
      "parking": {
        "lat": 12.104568,
        "lon": -68.288071
      }
    },
    {
      "slug": "51-invisibles",
      "name": "51. Invisibles",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/51-invisibles.md",
      "site": {
        "lat": 12.077486,
        "lon": -68.281606
      },
      "entry": {
        "lat": 12.077659,
        "lon": -68.280271
      },
      "parking": {
        "lat": 12.077695,
        "lon": -68.280147
      }
    },
    {
      "slug": "48-jeannies-glory",
      "name": "48. Jeannie's Glory",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/48-jeannies-glory.md",
      "site": {
        "lat": 12.086414,
        "lon": -68.284283
      },
      "entry": {
        "lat": 12.086629,
        "lon": -68.282787
      },
      "parking": {
        "lat": 12.086665,
        "lon": -68.28254
      }
    },
    {
      "slug": "18-jeff-davis-memorial",
      "name": "18. Jeff Davis Memorial",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/18-jeff-davis-memorial.md",
      "site": {
        "lat": 12.204265,
        "lon": -68.314453
      },
      "entry": {
        "lat": 12.204904,
        "lon": -68.313986
      },
      "parking": {
        "lat": 12.205161,
        "lon": -68.313857
      }
    },
    {
      "slug": "c-jerrys-reef",
      "name": "C. Jerry's Reef",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/c-jerrys-reef.md",
      "site": {
        "lat": 12.164683,
        "lon": -68.29505
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "j-joannes-sunchi",
      "name": "J. Joanne's Sunchi",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/j-joannes-sunchi.md",
      "site": {
        "lat": 12.14941,
        "lon": -68.315027
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "d-just-a-nice-dive",
      "name": "D. Just a Nice Dive",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/d-just-a-nice-dive.md",
      "site": {
        "lat": 12.156914,
        "lon": -68.291954
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "19-kallis-reef",
      "name": "19. Kalli's Reef",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/19-kallis-reef.md",
      "site": {
        "lat": 12.201643,
        "lon": -68.310955
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "09-karpata",
      "name": "9. Karpata",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/09-karpata.md",
      "site": {
        "lat": 12.218956,
        "lon": -68.352202
      },
      "entry": {
        "lat": 12.219349,
        "lon": -68.352014
      },
      "parking": {
        "lat": 12.219548,
        "lon": -68.351902
      }
    },
    {
      "slug": "f-keepsake",
      "name": "F. Keepsake",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/f-keepsake.md",
      "site": {
        "lat": 12.147055,
        "lon": -68.298622
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "y-knife",
      "name": "Y. Knife",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/y-knife.md",
      "site": {
        "lat": 12.168667,
        "lon": -68.313183
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "10-la-danias-leap",
      "name": "10. La Dania's Leap",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/10-la-danias-leap.md",
      "site": {
        "lat": 12.217582,
        "lon": -68.348173
      },
      "entry": {
        "lat": 12.218201,
        "lon": -68.348066
      },
      "parking": {
        "lat": 12.218704,
        "lon": -68.348147
      }
    },
    {
      "slug": "27-la-machaca",
      "name": "27. La Machaca",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/27-la-machaca.md",
      "site": {
        "lat": 12.171971,
        "lon": -68.289645
      },
      "entry": {
        "lat": 12.172321,
        "lon": -68.289111
      },
      "parking": {
        "lat": 12.172232,
        "lon": -68.288451
      }
    },
    {
      "slug": "47-larrys-lair",
      "name": "47. Larry's Lair",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/47-larrys-lair.md",
      "site": {
        "lat": 12.090217,
        "lon": -68.28497
      },
      "entry": {
        "lat": 12.090358,
        "lon": -68.283457
      },
      "parking": {
        "lat": 12.090379,
        "lon": -68.2832
      }
    },
    {
      "slug": "x-leonoras-reef",
      "name": "X. Leonora's Reef",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/x-leonoras-reef.md",
      "site": {
        "lat": 12.167429,
        "lon": -68.315531
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "40-lighthouse-point",
      "name": "40. Lighthouse Point",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/40-lighthouse-point.md",
      "site": {
        "lat": 12.114434,
        "lon": -68.29616
      },
      "entry": {
        "lat": 12.114108,
        "lon": -68.294899
      },
      "parking": {
        "lat": 12.114108,
        "lon": -68.294771
      }
    },
    {
      "slug": "55-margate-bay",
      "name": "55. Margate Bay",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/55-margate-bay.md",
      "site": {
        "lat": 12.050799,
        "lon": -68.272761
      },
      "entry": {
        "lat": 12.051555,
        "lon": -68.272149
      },
      "parking": {
        "lat": 12.051768,
        "lon": -68.271853
      }
    },
    {
      "slug": "t-mi-dushi",
      "name": "T. Mi Dushi",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/t-mi-dushi.md",
      "site": {
        "lat": 12.159972,
        "lon": -68.326002
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "h-montes-divi",
      "name": "H. Monte's Divi",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/h-montes-divi.md",
      "site": {
        "lat": 12.14565,
        "lon": -68.30855
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "p-munks-haven",
      "name": "P. Munk's Haven",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/p-munks-haven.md",
      "site": {
        "lat": 12.15156,
        "lon": -68.330208
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "e-nearest-point",
      "name": "E. Nearest Point",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/e-nearest-point.md",
      "site": {
        "lat": 12.148983,
        "lon": -68.29603
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "a-no-name-beach",
      "name": "A. No Name Beach",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/a-no-name-beach.md",
      "site": {
        "lat": 12.168717,
        "lon": -68.30515
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "07-nukove",
      "name": "7. Nukove",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/07-nukove.md",
      "site": {
        "lat": 12.240618,
        "lon": -68.413314
      },
      "entry": {
        "lat": 12.240712,
        "lon": -68.412275
      },
      "parking": {
        "lat": 12.240728,
        "lon": -68.41215
      }
    },
    {
      "slug": "20-oil-slick-leap",
      "name": "20. Oil Slick Leap",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/20-oil-slick-leap.md",
      "site": {
        "lat": 12.199913,
        "lon": -68.308788
      },
      "entry": {
        "lat": 12.200149,
        "lon": -68.308632
      },
      "parking": {
        "lat": 12.200248,
        "lon": -68.308552
      }
    },
    {
      "slug": "24-petries-pillar",
      "name": "24. Petries Pillar",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/24-petries-pillar.md",
      "site": {
        "lat": 12.186267,
        "lon": -68.297
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "53-pink-beach",
      "name": "53. Pink Beach",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/53-pink-beach.md",
      "site": {
        "lat": 12.066149,
        "lon": -68.283141
      },
      "entry": {
        "lat": 12.065934,
        "lon": -68.281692
      },
      "parking": {
        "lat": 12.065908,
        "lon": -68.281478
      }
    },
    {
      "slug": "02-playa-benge",
      "name": "2. Playa Benge",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/02-playa-benge.md",
      "site": {
        "lat": 12.29085,
        "lon": -68.413067
      },
      "entry": {
        "lat": 12.290169,
        "lon": -68.411502
      },
      "parking": {
        "lat": 12.289956,
        "lon": -68.411946
      }
    },
    {
      "slug": "03-playa-funchi",
      "name": "3. Playa Funchi",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/03-playa-funchi.md",
      "site": {
        "lat": 12.282449,
        "lon": -68.415336
      },
      "entry": {
        "lat": 12.282301,
        "lon": -68.413995
      },
      "parking": {
        "lat": 12.28234,
        "lon": -68.41377
      }
    },
    {
      "slug": "41-punt-vierkant",
      "name": "41. Punt Vierkant",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/41-punt-vierkant.md",
      "site": {
        "lat": 12.108627,
        "lon": -68.293081
      },
      "entry": {
        "lat": 12.109288,
        "lon": -68.292303
      },
      "parking": {
        "lat": 12.109645,
        "lon": -68.291885
      }
    },
    {
      "slug": "11-rappel",
      "name": "11. Rappel",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/11-rappel.md",
      "site": {
        "lat": 12.217162,
        "lon": -68.344
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "56-red-beryl",
      "name": "56. Red Beryl",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/56-red-beryl.md",
      "site": {
        "lat": 12.04655,
        "lon": -68.268957
      },
      "entry": {
        "lat": 12.046954,
        "lon": -68.268287
      },
      "parking": {
        "lat": 12.047054,
        "lon": -68.268083
      }
    },
    {
      "slug": "60-red-slave",
      "name": "60. Red Slave",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/60-red-slave.md",
      "site": {
        "lat": 12.025816,
        "lon": -68.252081
      },
      "entry": {
        "lat": 12.026288,
        "lon": -68.251255
      },
      "parking": {
        "lat": 12.026535,
        "lon": -68.251045
      }
    },
    {
      "slug": "28-reef-scientifico",
      "name": "28. Reef Scientifico",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/28-reef-scientifico.md",
      "site": {
        "lat": 12.171193,
        "lon": -68.289335
      },
      "entry": {
        "lat": 12.170737,
        "lon": -68.288344
      },
      "parking": {
        "lat": 12.171597,
        "lon": -68.287797
      }
    },
    {
      "slug": "i-rock-pile",
      "name": "I. Rock Pile",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/i-rock-pile.md",
      "site": {
        "lat": 12.147917,
        "lon": -68.311183
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "50-salt-city",
      "name": "50. Salt City",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/50-salt-city.md",
      "site": {
        "lat": 12.08142,
        "lon": -68.28313
      },
      "entry": {
        "lat": 12.081829,
        "lon": -68.281515
      },
      "parking": {
        "lat": 12.082233,
        "lon": -68.281446
      }
    },
    {
      "slug": "49-salt-pier",
      "name": "49. Salt Pier",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/49-salt-pier.md",
      "site": {
        "lat": 12.083135,
        "lon": -68.2832
      },
      "entry": {
        "lat": 12.083413,
        "lon": -68.282025
      },
      "parking": {
        "lat": 12.083581,
        "lon": -68.281869
      }
    },
    {
      "slug": "z-sampler",
      "name": "Z. Sampler",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/z-sampler.md",
      "site": {
        "lat": 12.16896,
        "lon": -68.310059
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "r-sharons-serenity",
      "name": "R. Sharon's Serenity",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/r-sharons-serenity.md",
      "site": {
        "lat": 12.155074,
        "lon": -68.329146
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "25-small-wall",
      "name": "25. Small Wall",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/25-small-wall.md",
      "site": {
        "lat": 12.179567,
        "lon": -68.2938
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "32-something-special",
      "name": "32. Something Special",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/32-something-special.md",
      "site": {
        "lat": 12.160798,
        "lon": -68.28394
      },
      "entry": {
        "lat": 12.161377,
        "lon": -68.283452
      },
      "parking": {
        "lat": 12.161435,
        "lon": -68.283404
      }
    },
    {
      "slug": "l-south-bay",
      "name": "L. South Bay",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/l-south-bay.md",
      "site": {
        "lat": 12.14965,
        "lon": -68.320133
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "o-south-west-corner",
      "name": "O. South West Corner",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/o-south-west-corner.md",
      "site": {
        "lat": 12.14955,
        "lon": -68.3295
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "59-sweet-dreams",
      "name": "59. Sweet Dreams",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/59-sweet-dreams.md",
      "site": {
        "lat": 12.033658,
        "lon": -68.262284
      },
      "entry": {
        "lat": 12.034321,
        "lon": -68.261544
      },
      "parking": {
        "lat": 12.03448,
        "lon": -68.261372
      }
    },
    {
      "slug": "42-the-lake",
      "name": "42. The Lake",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/42-the-lake.md",
      "site": {
        "lat": 12.106561,
        "lon": -68.290919
      },
      "entry": {
        "lat": 12.107075,
        "lon": -68.290184
      },
      "parking": {
        "lat": 12.107206,
        "lon": -68.290066
      }
    },
    {
      "slug": "13-tolo",
      "name": "13. Tolo (Ol' Blue)",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/13-tolo.md",
      "site": {
        "lat": 12.2145,
        "lon": -68.337427
      },
      "entry": {
        "lat": 12.215317,
        "lon": -68.33752
      },
      "parking": {
        "lat": 12.215411,
        "lon": -68.337364
      }
    },
    {
      "slug": "52-toris-reef",
      "name": "52. Tori's Reef",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/52-toris-reef.md",
      "site": {
        "lat": 12.070949,
        "lon": -68.281955
      },
      "entry": {
        "lat": 12.070587,
        "lon": -68.280512
      },
      "parking": {
        "lat": 12.07054,
        "lon": -68.28033
      }
    },
    {
      "slug": "33-town-pier",
      "name": "33. Town Pier",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/33-town-pier.md",
      "site": {
        "lat": 12.150417,
        "lon": -68.278458
      },
      "entry": {
        "lat": 12.150107,
        "lon": -68.278066
      },
      "parking": {
        "lat": 12.150259,
        "lon": -68.277208
      }
    },
    {
      "slug": "turtle-city",
      "name": "Turtle City",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/turtle-city.md",
      "site": {
        "lat": 12.092221,
        "lon": -68.227574
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "q-twixt",
      "name": "Q. Twixt",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/q-twixt.md",
      "site": {
        "lat": 12.153658,
        "lon": -68.330133
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "s-valeries-hill",
      "name": "S. Valerie's Hill",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/s-valeries-hill.md",
      "site": {
        "lat": 12.157276,
        "lon": -68.327483
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "58-vista-blue",
      "name": "58. Vista Blue",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/58-vista-blue.md",
      "site": {
        "lat": 12.035379,
        "lon": -68.263958
      },
      "entry": {
        "lat": 12.036078,
        "lon": -68.263088
      },
      "parking": {
        "lat": 12.036246,
        "lon": -68.262836
      }
    },
    {
      "slug": "05-wayaka",
      "name": "5. Wayaka",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/05-wayaka.md",
      "site": {
        "lat": 12.26925,
        "lon": -68.414983
      },
      "entry": {
        "lat": 12.269681,
        "lon": -68.413877
      },
      "parking": {
        "lat": 12.269566,
        "lon": -68.413711
      }
    },
    {
      "slug": "17-webers-joy",
      "name": "17. Weber's Joy (Witch's Hut)",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/17-webers-joy.md",
      "site": {
        "lat": 12.206184,
        "lon": -68.316856
      },
      "entry": {
        "lat": 12.206482,
        "lon": -68.316599
      },
      "parking": {
        "lat": 12.206655,
        "lon": -68.316507
      }
    },
    {
      "slug": "62-white-hole",
      "name": "62. White Hole",
      "region": "bonaire",
      "type": "boat",
      "file": "regions/bonaire/sites/62-white-hole.md",
      "site": {
        "lat": 12.094222,
        "lon": -68.228019
      },
      "entry": null,
      "parking": null
    },
    {
      "slug": "54-white-slave",
      "name": "54. White Slave",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/54-white-slave.md",
      "site": {
        "lat": 12.05688,
        "lon": -68.282529
      },
      "entry": {
        "lat": 12.057598,
        "lon": -68.280941
      },
      "parking": {
        "lat": 12.057693,
        "lon": -68.280759
      }
    },
    {
      "slug": "61-willemstoren-lighthouse",
      "name": "61. Willemstoren Lighthouse",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/61-willemstoren-lighthouse.md",
      "site": {
        "lat": 12.026996,
        "lon": -68.236674
      },
      "entry": {
        "lat": 12.027999,
        "lon": -68.237291
      },
      "parking": {
        "lat": 12.028287,
        "lon": -68.237489
      }
    },
    {
      "slug": "36-windsock",
      "name": "36. Windsock",
      "region": "bonaire",
      "type": "shore",
      "file": "regions/bonaire/sites/36-windsock.md",
      "site": {
        "lat": 12.132879,
        "lon": -68.283334
      },
      "entry": {
        "lat": 12.13236,
        "lon": -68.282931
      },
      "parking": {
        "lat": 12.132255,
        "lon": -68.282658
      }
    },
    {
      "slug": "agate-beach-county-park",
      "name": "Agate Beach County Park",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/agate-beach-county-park.md",
      "site": {
        "lat": 48.430817,
        "lon": -122.887589
      },
      "entry": {
        "lat": 48.429218,
        "lon": -122.877231
      },
      "parking": {
        "lat": 48.429265,
        "lon": -122.87685
      }
    },
    {
      "slug": "agate-pass",
      "name": "Agate Pass",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/agate-pass.md",
      "site": {
        "lat": 47.7124,
        "lon": -122.5661
      },
      "entry": {
        "lat": 47.711983,
        "lon": -122.563831
      },
      "parking": {
        "lat": 47.711761,
        "lon": -122.563847
      }
    },
    {
      "slug": "alki-beach-park",
      "name": "Alki Beach Park (Junkyard)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/alki-beach-park.md",
      "site": {
        "lat": 47.57968,
        "lon": -122.4145
      },
      "entry": {
        "lat": 47.578369,
        "lon": -122.414576
      },
      "parking": {
        "lat": 47.578225,
        "lon": -122.413876
      }
    },
    {
      "slug": "alki-pipeline",
      "name": "Alki Pipeline",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/alki-pipeline.md",
      "site": {
        "lat": 47.569906,
        "lon": -122.41661
      },
      "entry": {
        "lat": 47.572449,
        "lon": -122.413841
      },
      "parking": {
        "lat": 47.572237,
        "lon": -122.413031
      }
    },
    {
      "slug": "brown-rock",
      "name": "Brown Rock",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/brown-rock.md",
      "site": {
        "lat": 48.604216,
        "lon": -122.812144
      },
      "parking": {
        "lat": 48.606394,
        "lon": -122.816768
      },
      "entry": {
        "lat": 48.606007,
        "lon": -122.816522
      }
    },
    {
      "slug": "burrows-pass",
      "name": "Burrows Pass (Skyline Wall)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/burrows-pass.md",
      "site": {
        "lat": 48.49042,
        "lon": -122.69148
      },
      "entry": {
        "lat": 48.492318,
        "lon": -122.687631
      },
      "parking": {
        "lat": 48.492507,
        "lon": -122.687545
      }
    },
    {
      "slug": "camano-island-state-park",
      "name": "Camano Island State Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/camano-island-state-park.md",
      "site": {
        "lat": 48.1183,
        "lon": -122.491
      },
      "entry": {
        "lat": 48.12108,
        "lon": -122.490984
      },
      "parking": {
        "lat": 48.121571,
        "lon": -122.491212
      }
    },
    {
      "slug": "deadman-bay",
      "name": "Deadman Bay",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/deadman-bay.md",
      "site": {
        "lat": 48.5124,
        "lon": -123.1472
      },
      "parking": {
        "lat": 48.513815,
        "lon": -123.144599
      },
      "entry": {
        "lat": 48.513147,
        "lon": -123.145216
      }
    },
    {
      "slug": "eagle-cove",
      "name": "Eagle Cove",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/eagle-cove.md",
      "site": {
        "lat": 48.4593,
        "lon": -123.0305
      },
      "entry": {
        "lat": 48.461618,
        "lon": -123.032128
      },
      "parking": {
        "lat": 48.463033,
        "lon": -123.032675
      }
    },
    {
      "slug": "day-island-wall",
      "name": "Day Island Wall",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/day-island-wall.md",
      "site": {
        "lat": 47.24302,
        "lon": -122.564984
      },
      "parking": {
        "lat": 47.242901,
        "lon": -122.562685
      },
      "entry": {
        "lat": 47.242965,
        "lon": -122.563544
      }
    },
    {
      "slug": "ed-munro-seahurst-park",
      "name": "Ed Munro Seahurst Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/ed-munro-seahurst-park.md",
      "site": {
        "lat": 47.479262,
        "lon": -122.366517
      },
      "entry": {
        "lat": 47.478341,
        "lon": -122.363888
      },
      "parking": {
        "lat": 47.477705,
        "lon": -122.362877
      }
    },
    {
      "slug": "edmonds-marina-beach",
      "name": "Edmonds Marina Beach (Oil Dock)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/edmonds-marina-beach.md",
      "site": {
        "lat": 47.80441,
        "lon": -122.39792
      },
      "entry": {
        "lat": 47.804706,
        "lon": -122.394792
      },
      "parking": {
        "lat": 47.804724,
        "lon": -122.394138
      }
    },
    {
      "slug": "edmonds-underwater-park",
      "name": "Edmonds Underwater Park (Brackett's Landing)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/edmonds-underwater-park.md",
      "site": {
        "lat": 47.81574,
        "lon": -122.38457
      },
      "entry": {
        "lat": 47.813587,
        "lon": -122.382224
      },
      "parking": {
        "lat": 47.813236,
        "lon": -122.382132
      }
    },
    {
      "slug": "fidalgo-head",
      "name": "Fidalgo Head",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/fidalgo-head.md",
      "site": {
        "lat": 48.49216,
        "lon": -122.70335
      },
      "entry": {
        "lat": 48.497048,
        "lon": -122.700551
      },
      "parking": {
        "lat": 48.497994,
        "lon": -122.700806
      }
    },
    {
      "slug": "fort-flagler-fishing-pier",
      "name": "Fort Flagler Fishing Pier",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fort-flagler-fishing-pier.md",
      "site": {
        "lat": 48.09127,
        "lon": -122.68855
      },
      "entry": {
        "lat": 48.091333,
        "lon": -122.692536
      },
      "parking": {
        "lat": 48.091336,
        "lon": -122.693132
      }
    },
    {
      "slug": "fort-ward",
      "name": "Fort Ward Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fort-ward.md",
      "site": {
        "lat": 47.58597,
        "lon": -122.533532
      },
      "entry": {
        "lat": 47.587812,
        "lon": -122.531236
      },
      "parking": {
        "lat": 47.588358,
        "lon": -122.531159
      }
    },
    {
      "slug": "fort-worden-pier",
      "name": "Fort Worden Pier",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fort-worden-pier.md",
      "site": {
        "lat": 48.1356,
        "lon": -122.759
      },
      "entry": {
        "lat": 48.136278,
        "lon": -122.761603
      },
      "parking": {
        "lat": 48.136147,
        "lon": -122.762059
      }
    },
    {
      "slug": "fox-island-bridge",
      "name": "Fox Island Bridge",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fox-island-bridge.md",
      "site": {
        "lat": 47.276092,
        "lon": -122.650053
      },
      "parking": {
        "lat": 47.274066,
        "lon": -122.651032
      },
      "entry": {
        "lat": 47.274115,
        "lon": -122.650954
      }
    },
    {
      "slug": "fox-island-east-wall",
      "name": "Fox Island East Wall",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fox-island-east-wall.md",
      "site": {
        "lat": 47.22813,
        "lon": -122.589701
      },
      "parking": {
        "lat": 47.228377,
        "lon": -122.591763
      },
      "entry": {
        "lat": 47.228206,
        "lon": -122.590572
      }
    },
    {
      "slug": "fox-island-west-wall",
      "name": "Fox Island West Wall",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fox-island-west-wall.md",
      "site": {
        "lat": 47.239217,
        "lon": -122.63294
      },
      "parking": {
        "lat": 47.239633,
        "lon": -122.631492
      },
      "entry": {
        "lat": 47.239512,
        "lon": -122.631841
      }
    },
    {
      "slug": "golden-gardens-park",
      "name": "Golden Gardens Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/golden-gardens-park.md",
      "site": {
        "lat": 47.691804,
        "lon": -122.406353
      },
      "entry": {
        "lat": 47.691797,
        "lon": -122.404743
      },
      "parking": {
        "lat": 47.692346,
        "lon": -122.403316
      }
    },
    {
      "slug": "green-point",
      "name": "Green Point",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/green-point.md",
      "site": {
        "lat": 48.49995,
        "lon": -122.70132
      },
      "entry": {
        "lat": 48.497675,
        "lon": -122.70124
      },
      "parking": {
        "lat": 48.497994,
        "lon": -122.700806
      }
    },
    {
      "slug": "hood-canal-bridge-east",
      "name": "Hood Canal Bridge East Side",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/hood-canal-bridge-east.md",
      "site": {
        "lat": 47.854001,
        "lon": -122.6135
      },
      "entry": {
        "lat": 47.856147,
        "lon": -122.608656
      },
      "parking": {
        "lat": 47.856744,
        "lon": -122.607336
      }
    },
    {
      "slug": "hood-canal-bridge-west",
      "name": "Hood Canal Bridge West Side",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/hood-canal-bridge-west.md",
      "site": {
        "lat": 47.8659,
        "lon": -122.634821
      },
      "entry": {
        "lat": 47.867908,
        "lon": -122.635022
      },
      "parking": {
        "lat": 47.868277,
        "lon": -122.634963
      }
    },
    {
      "slug": "harper-fishing-pier",
      "name": "Harper Fishing Pier (Barbara G)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/harper-fishing-pier.md",
      "site": {
        "lat": 47.522573,
        "lon": -122.517997
      },
      "entry": {
        "lat": 47.522023,
        "lon": -122.519617
      },
      "parking": {
        "lat": 47.522111,
        "lon": -122.519716
      }
    },
    {
      "slug": "illahee-state-park",
      "name": "Illahee State Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/illahee-state-park.md",
      "site": {
        "lat": 47.600492,
        "lon": -122.593673
      },
      "entry": {
        "lat": 47.59964,
        "lon": -122.595569
      },
      "parking": {
        "lat": 47.599929,
        "lon": -122.5962
      }
    },
    {
      "slug": "illahee-town-dock",
      "name": "Illahee Town Dock",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/illahee-town-dock.md",
      "site": {
        "lat": 47.612796,
        "lon": -122.59371
      },
      "entry": {
        "lat": 47.612635,
        "lon": -122.596063
      },
      "parking": {
        "lat": 47.612655,
        "lon": -122.596508
      }
    },
    {
      "slug": "kayak-point",
      "name": "Kayak Point County Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/kayak-point.md",
      "site": {
        "lat": 48.136,
        "lon": -122.3695
      },
      "entry": {
        "lat": 48.136101,
        "lon": -122.36789
      },
      "parking": {
        "lat": 48.136423,
        "lon": -122.366173
      }
    },
    {
      "slug": "keystone-jetty",
      "name": "Keystone Jetty (Fort Casey)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/keystone-jetty.md",
      "site": {
        "lat": 48.15683,
        "lon": -122.67062
      },
      "entry": {
        "lat": 48.1576,
        "lon": -122.671052
      },
      "parking": {
        "lat": 48.157895,
        "lon": -122.670765
      }
    },
    {
      "slug": "les-davis-pier",
      "name": "Les Davis Pier",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/les-davis-pier.md",
      "site": {
        "lat": 47.284782,
        "lon": -122.483209
      },
      "entry": {
        "lat": 47.28412,
        "lon": -122.484223
      },
      "parking": {
        "lat": 47.283239,
        "lon": -122.48257
      }
    },
    {
      "slug": "lime-kiln-point",
      "name": "Lime Kiln Point",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/lime-kiln-point.md",
      "site": {
        "lat": 48.515457,
        "lon": -123.1531
      },
      "parking": {
        "lat": 48.515222,
        "lon": -123.150188
      },
      "entry": {
        "lat": 48.515599,
        "lon": -123.152044
      }
    },
    {
      "slug": "low-island",
      "name": "Low Island (San Juan County Park North Beach)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/low-island.md",
      "site": {
        "lat": 48.543504,
        "lon": -123.163626
      },
      "parking": {
        "lat": 48.542818,
        "lon": -123.16045
      },
      "entry": {
        "lat": 48.543312,
        "lon": -123.160719
      }
    },
    {
      "slug": "mukilteo-edgewater-beach-park",
      "name": "Mukilteo Edgewater Beach Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/mukilteo-edgewater-beach-park.md",
      "site": {
        "lat": 47.954108,
        "lon": -122.288743
      },
      "entry": {
        "lat": 47.952161,
        "lon": -122.289376
      },
      "parking": {
        "lat": 47.952096,
        "lon": -122.290031
      }
    },
    {
      "slug": "mukilteo-lighthouse-park",
      "name": "Mukilteo Lighthouse Park (Clay Wall)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/mukilteo-lighthouse-park.md",
      "site": {
        "lat": 47.9466,
        "lon": -122.3093
      },
      "entry": {
        "lat": 47.946514,
        "lon": -122.307873
      },
      "parking": {
        "lat": 47.946282,
        "lon": -122.307248
      }
    },
    {
      "slug": "mukilteo-t-dock",
      "name": "Mukilteo T-Dock",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/mukilteo-t-dock.md",
      "site": {
        "lat": 47.95029,
        "lon": -122.30297
      },
      "entry": {
        "lat": 47.949416,
        "lon": -122.302541
      },
      "parking": {
        "lat": 47.949328,
        "lon": -122.302664
      }
    },
    {
      "slug": "octopus-hole",
      "name": "Octopus Hole",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/octopus-hole.md",
      "site": {
        "lat": 47.445874,
        "lon": -123.113249
      },
      "parking": {
        "lat": 47.446563,
        "lon": -123.114322
      },
      "entry": {
        "lat": 47.446565,
        "lon": -123.113949
      }
    },
    {
      "slug": "old-man-house-park",
      "name": "Old Man House Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/old-man-house-park.md",
      "site": {
        "lat": 47.7241,
        "lon": -122.554
      },
      "entry": {
        "lat": 47.723938,
        "lon": -122.557699
      },
      "parking": {
        "lat": 47.724294,
        "lon": -122.558222
      }
    },
    {
      "slug": "picnic-point-park",
      "name": "Picnic Point Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/picnic-point-park.md",
      "site": {
        "lat": 47.88024,
        "lon": -122.33748
      },
      "entry": {
        "lat": 47.880524,
        "lon": -122.333531
      },
      "parking": {
        "lat": 47.880211,
        "lon": -122.332066
      }
    },
    {
      "slug": "point-hudson",
      "name": "Point Hudson",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/point-hudson.md",
      "site": {
        "lat": 48.11544,
        "lon": -122.75062
      },
      "parking": {
        "lat": 48.116414,
        "lon": -122.751558
      },
      "entry": {
        "lat": 48.115995,
        "lon": -122.751183
      }
    },
    {
      "slug": "point-white-dock",
      "name": "Point White Dock (Crystal Springs Pier)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/point-white-dock.md",
      "site": {
        "lat": 47.599368,
        "lon": -122.577609
      },
      "entry": {
        "lat": 47.599824,
        "lon": -122.576689
      },
      "parking": {
        "lat": 47.599953,
        "lon": -122.576298
      }
    },
    {
      "slug": "point-whitney",
      "name": "Point Whitney",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/point-whitney.md",
      "site": {
        "lat": 47.76398,
        "lon": -122.85172
      },
      "entry": {
        "lat": 47.762059,
        "lon": -122.85249
      },
      "parking": {
        "lat": 47.76199,
        "lon": -122.852503
      }
    },
    {
      "slug": "potlatch-state-park",
      "name": "Potlatch State Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/potlatch-state-park.md",
      "site": {
        "lat": 47.361622,
        "lon": -123.15338
      },
      "parking": {
        "lat": 47.361782,
        "lon": -123.156374
      },
      "entry": {
        "lat": 47.361734,
        "lon": -123.15574
      }
    },
    {
      "slug": "redondo",
      "name": "Redondo",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/redondo.md",
      "site": {
        "lat": 47.3493,
        "lon": -122.3273
      },
      "entry": {
        "lat": 47.348601,
        "lon": -122.324411
      },
      "parking": {
        "lat": 47.348317,
        "lon": -122.324071
      }
    },
    {
      "slug": "reuben-tarte",
      "name": "Reuben Tarte County Park",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/reuben-tarte.md",
      "site": {
        "lat": 48.613754,
        "lon": -123.098057
      },
      "parking": {
        "lat": 48.611957,
        "lon": -123.10075
      },
      "entry": {
        "lat": 48.612587,
        "lon": -123.098132
      }
    },
    {
      "slug": "richmond-beach-park",
      "name": "Richmond Beach Park (Richmond Beach Saltwater Park)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/richmond-beach-park.md",
      "site": {
        "lat": 47.76266,
        "lon": -122.38776
      },
      "entry": {
        "lat": 47.763413,
        "lon": -122.385973
      },
      "parking": {
        "lat": 47.764689,
        "lon": -122.383811
      }
    },
    {
      "slug": "rockaway-beach",
      "name": "Rockaway Beach (Norrander's Reef)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/rockaway-beach.md",
      "site": {
        "lat": 47.5992,
        "lon": -122.49606
      },
      "entry": {
        "lat": 47.599182,
        "lon": -122.498575
      },
      "parking": {
        "lat": 47.598768,
        "lon": -122.498591
      }
    },
    {
      "slug": "rosario-beach",
      "name": "Rosario Beach",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/rosario-beach.md",
      "site": {
        "lat": 48.41745,
        "lon": -122.6668
      },
      "entry": {
        "lat": 48.417563,
        "lon": -122.6637
      },
      "parking": {
        "lat": 48.4183,
        "lon": -122.662734
      }
    },
    {
      "slug": "salt-water-state-park",
      "name": "Saltwater State Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/salt-water-state-park.md",
      "site": {
        "lat": 47.37287,
        "lon": -122.328268
      },
      "entry": {
        "lat": 47.372431,
        "lon": -122.324328
      },
      "parking": {
        "lat": 47.372665,
        "lon": -122.323955
      }
    },
    {
      "slug": "scenic-beach",
      "name": "Scenic Beach",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/scenic-beach.md",
      "site": {
        "lat": 47.65104,
        "lon": -122.85048
      },
      "entry": {
        "lat": 47.650009,
        "lon": -122.846938
      },
      "parking": {
        "lat": 47.649207,
        "lon": -122.845768
      }
    },
    {
      "slug": "seacrest-cove-1",
      "name": "Seacrest Cove 1",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/seacrest-cove-1.md",
      "site": {
        "lat": 47.588105,
        "lon": -122.376548
      },
      "entry": {
        "lat": 47.58737,
        "lon": -122.377862
      },
      "parking": {
        "lat": 47.586978,
        "lon": -122.377943
      }
    },
    {
      "slug": "seacrest-cove-2",
      "name": "Seacrest Cove 2",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/seacrest-cove-2.md",
      "site": {
        "lat": 47.58932,
        "lon": -122.37826
      },
      "entry": {
        "lat": 47.588696,
        "lon": -122.379871
      },
      "parking": {
        "lat": 47.588514,
        "lon": -122.380105
      }
    },
    {
      "slug": "seacrest-cove-3",
      "name": "Seacrest Cove 3",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/seacrest-cove-3.md",
      "site": {
        "lat": 47.590522,
        "lon": -122.380062
      },
      "entry": {
        "lat": 47.590001,
        "lon": -122.381387
      },
      "parking": {
        "lat": 47.590011,
        "lon": -122.381719
      }
    },
    {
      "slug": "smallpox-bay",
      "name": "Smallpox Bay (San Juan County Park)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/smallpox-bay.md",
      "site": {
        "lat": 48.5406,
        "lon": -123.162
      },
      "parking": {
        "lat": 48.541877,
        "lon": -123.159678
      },
      "entry": {
        "lat": 48.541476,
        "lon": -123.159834
      }
    },
    {
      "slug": "sund-rock-north-wall",
      "name": "Sund Rock North Wall",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/sund-rock-north-wall.md",
      "site": {
        "lat": 47.436223,
        "lon": -123.119477
      },
      "parking": {
        "lat": 47.435316,
        "lon": -123.120486
      },
      "entry": {
        "lat": 47.435722,
        "lon": -123.12026
      }
    },
    {
      "slug": "sund-rock-south-wall",
      "name": "Sund Rock South Wall",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/sund-rock-south-wall.md",
      "site": {
        "lat": 47.434256,
        "lon": -123.11959
      },
      "parking": {
        "lat": 47.435316,
        "lon": -123.120486
      },
      "entry": {
        "lat": 47.434743,
        "lon": -123.120024
      }
    },
    {
      "slug": "sunnyside-beach-park",
      "name": "Sunnyside Beach Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/sunnyside-beach-park.md",
      "site": {
        "lat": 47.178264,
        "lon": -122.5922
      },
      "parking": {
        "lat": 47.177167,
        "lon": -122.589993
      },
      "entry": {
        "lat": 47.17794,
        "lon": -122.590275
      }
    },
    {
      "slug": "sunrise-beach-park",
      "name": "Sunrise Beach Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/sunrise-beach-park.md",
      "site": {
        "lat": 47.347656,
        "lon": -122.5556
      },
      "parking": {
        "lat": 47.349611,
        "lon": -122.557409
      },
      "entry": {
        "lat": 47.349331,
        "lon": -122.55602
      }
    },
    {
      "slug": "suquamish-dock",
      "name": "Suquamish Dock",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/suquamish-dock.md",
      "site": {
        "lat": 47.7291,
        "lon": -122.549
      },
      "entry": {
        "lat": 47.72901,
        "lon": -122.551825
      },
      "parking": {
        "lat": 47.729221,
        "lon": -122.551809
      }
    },
    {
      "slug": "three-tree-point-north",
      "name": "Three Tree Point (North)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/three-tree-point-north.md",
      "site": {
        "lat": 47.45336,
        "lon": -122.38006
      },
      "entry": {
        "lat": 47.452233,
        "lon": -122.379252
      },
      "parking": {
        "lat": 47.451762,
        "lon": -122.37886
      }
    },
    {
      "slug": "three-tree-point-south",
      "name": "Three Tree Point (South)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/three-tree-point-south.md",
      "site": {
        "lat": 47.449284,
        "lon": -122.379016
      },
      "entry": {
        "lat": 47.44997,
        "lon": -122.378898
      },
      "parking": {
        "lat": 47.450144,
        "lon": -122.378865
      }
    },
    {
      "slug": "tramp-harbor-dock",
      "name": "Tramp Harbor Dock",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/tramp-harbor-dock.md",
      "site": {
        "lat": 47.41365,
        "lon": -122.436302
      },
      "entry": {
        "lat": 47.413135,
        "lon": -122.437651
      },
      "parking": {
        "lat": 47.413148,
        "lon": -122.437767
      }
    },
    {
      "slug": "twanoh-state-park",
      "name": "Twanoh State Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/twanoh-state-park.md",
      "site": {
        "lat": 47.380753,
        "lon": -122.969831
      },
      "parking": {
        "lat": 47.37915,
        "lon": -122.97268
      },
      "entry": {
        "lat": 47.379349,
        "lon": -122.971934
      }
    },
    {
      "slug": "twin-spit",
      "name": "Twin Spit",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/twin-spit.md",
      "site": {
        "lat": 47.92729,
        "lon": -122.617043
      },
      "parking": {
        "lat": 47.926697,
        "lon": -122.615643
      },
      "entry": {
        "lat": 47.926785,
        "lon": -122.615828
      }
    },
    {
      "slug": "union-wharf",
      "name": "Union Wharf",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/union-wharf.md",
      "site": {
        "lat": 48.11189,
        "lon": -122.75435
      },
      "entry": {
        "lat": 48.114344,
        "lon": -122.755067
      },
      "parking": {
        "lat": 48.114982,
        "lon": -122.755759
      }
    },
    {
      "slug": "warren-avenue-bridge",
      "name": "Warren Avenue Bridge",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/warren-avenue-bridge.md",
      "site": {
        "lat": 47.578782,
        "lon": -122.632393
      },
      "entry": {
        "lat": 47.578183,
        "lon": -122.632519
      },
      "parking": {
        "lat": 47.577686,
        "lon": -122.631650
      }
    },
    {
      "slug": "port-washington-narrows",
      "name": "Port Washington Narrows",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/port-washington-narrows.md",
      "site": {
        "lat": 47.570105,
        "lon": -122.618693
      },
      "entry": {
        "lat": 47.570424,
        "lon": -122.617609
      },
      "parking": {
        "lat": 47.570440,
        "lon": -122.616692
      }
    },
    {
      "slug": "ediz-hook",
      "name": "Ediz Hook (Inner Harbor)",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/ediz-hook.md",
      "site": {
        "lat": 48.140383,
        "lon": -123.430747
      },
      "entry": {
        "lat": 48.141467,
        "lon": -123.430125
      },
      "parking": {
        "lat": 48.141628,
        "lon": -123.428575
      }
    },
    {
      "slug": "freshwater-bay",
      "name": "Freshwater Bay (County Park)",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/freshwater-bay.md",
      "site": {
        "lat": 48.15111,
        "lon": -123.63571
      },
      "entry": {
        "lat": 48.146525,
        "lon": -123.641596
      },
      "parking": {
        "lat": 48.146296,
        "lon": -123.641655
      }
    },
    {
      "slug": "north-beach",
      "name": "North Beach",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/north-beach.md",
      "site": {
        "lat": 48.14529,
        "lon": -122.78255
      },
      "entry": {
        "lat": 48.142469,
        "lon": -122.782162
      },
      "parking": {
        "lat": 48.142315,
        "lon": -122.782393
      }
    },
    {
      "slug": "one-mile-beach",
      "name": "One Mile Beach",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/one-mile-beach.md",
      "site": {
        "lat": 48.27378,
        "lon": -124.31724
      },
      "entry": {
        "lat": 48.271908,
        "lon": -124.316772
      },
      "parking": {
        "lat": 48.266619,
        "lon": -124.299257
      }
    },
    {
      "slug": "pinnacle-rock",
      "name": "Pinnacle Rock",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/pinnacle-rock.md",
      "site": {
        "lat": 48.32717,
        "lon": -124.46778
      },
      "entry": {
        "lat": 48.323751,
        "lon": -124.469411
      },
      "parking": {
        "lat": 48.323537,
        "lon": -124.469084
      }
    },
    {
      "slug": "salt-creek",
      "name": "Salt Creek (Tongue Point)",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/salt-creek.md",
      "site": {
        "lat": 48.1695,
        "lon": -123.706
      },
      "entry": {
        "lat": 48.166688,
        "lon": -123.704333
      },
      "parking": {
        "lat": 48.166488,
        "lon": -123.704596
      }
    },
    {
      "slug": "sekiu",
      "name": "Sekiu Jetty",
      "region": "strait-of-juan-de-fuca",
      "type": "shore",
      "file": "regions/strait-of-juan-de-fuca/sites/sekiu.md",
      "site": {
        "lat": 48.26852,
        "lon": -124.29716
      },
      "entry": {
        "lat": 48.266559,
        "lon": -124.298775
      },
      "parking": {
        "lat": 48.266619,
        "lon": -124.299257
      }
    },
    {
      "slug": "fay-bainbridge",
      "name": "Fay Bainbridge Park",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/fay-bainbridge.md",
      "site": {
        "lat": 47.70333,
        "lon": -122.50332
      },
      "entry": {
        "lat": 47.70247,
        "lon": -122.506418
      },
      "parking": {
        "lat": 47.702303,
        "lon": -122.507252
      }
    },
    {
      "slug": "lake-crescent-east-beach",
      "name": "Lake Crescent East Beach",
      "region": "washington-state-lakes",
      "type": "shore",
      "file": "regions/washington-state-lakes/sites/lake-crescent-east-beach.md",
      "site": {
        "lat": 48.085275,
        "lon": -123.744945
      },
      "entry": {
        "lat": 48.085592,
        "lon": -123.743128
      },
      "parking": {
        "lat": 48.08561,
        "lon": -123.743013
      }
    },
    {
      "slug": "sledgehammer-point",
      "name": "Sledgehammer Point",
      "region": "washington-state-lakes",
      "type": "shore",
      "file": "regions/washington-state-lakes/sites/sledgehammer-point.md",
      "site": {
        "lat": 48.071896,
        "lon": -123.774735
      },
      "entry": {
        "lat": 48.071892,
        "lon": -123.774306
      },
      "parking": {
        "lat": 48.071918,
        "lon": -123.774151
      }
    },
    {
      "slug": "madison-park-corsair",
      "name": "Madison Park Corsair",
      "region": "washington-state-lakes",
      "type": "shore",
      "file": "regions/washington-state-lakes/sites/madison-park-corsair.md",
      "site": {
        "lat": 47.634781,
        "lon": -122.274523
      },
      "entry": {
        "lat": 47.635375,
        "lon": -122.276518
      },
      "parking": {
        "lat": 47.635382,
        "lon": -122.277124
      }
    },
    {
      "slug": "denny-blaine-park",
      "name": "Denny Blaine Park",
      "region": "washington-state-lakes",
      "type": "shore",
      "file": "regions/washington-state-lakes/sites/denny-blaine-park.md",
      "site": {
        "lat": 47.620165,
        "lon": -122.278433
      },
      "entry": {
        "lat": 47.620231,
        "lon": -122.27997
      },
      "parking": {
        "lat": 47.62014,
        "lon": -122.280568
      }
    },
    {
      "slug": "titlow-beach",
      "name": "Titlow Beach",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/titlow-beach.md",
      "site": {
        "lat": 47.247453,
        "lon": -122.554523
      },
      "parking": {
        "lat": 47.246689,
        "lon": -122.552587
      },
      "entry": {
        "lat": 47.247069,
        "lon": -122.553515
      }
    },
    {
      "slug": "tolmie",
      "name": "Tolmie State Park (Tolmie Barges)",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/tolmie.md",
      "site": {
        "lat": 47.12435,
        "lon": -122.77002
      },
      "parking": {
        "lat": 47.119935,
        "lon": -122.776219
      },
      "entry": {
        "lat": 47.120935,
        "lon": -122.776101
      }
    },
    {
      "slug": "south-beach",
      "name": "South Beach (American Camp)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/south-beach.md",
      "site": {
        "lat": 48.454652,
        "lon": -123.006985
      },
      "parking": {
        "lat": 48.456488,
        "lon": -123.006867
      },
      "entry": {
        "lat": 48.456381,
        "lon": -123.006867
      }
    },
    {
      "slug": "doe-bay",
      "name": "Doe Bay",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/doe-bay.md",
      "site": {
        "lat": 48.6388,
        "lon": -122.78
      },
      "parking": {
        "lat": 48.641849,
        "lon": -122.781417
      },
      "entry": {
        "lat": 48.640743,
        "lon": -122.78154
      }
    },
    {
      "slug": "spencer-spit",
      "name": "Spencer Spit State Park (Frost Island)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/spencer-spit.md",
      "site": {
        "lat": 48.53904,
        "lon": -122.84967
      },
      "parking": {
        "lat": 48.535963,
        "lon": -122.859324
      },
      "entry": {
        "lat": 48.536531,
        "lon": -122.851814
      }
    },
    {
      "slug": "odlin-county-park-north",
      "name": "Odlin County Park (North)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/odlin-county-park-north.md",
      "site": {
        "lat": 48.56146,
        "lon": -122.89298
      },
      "parking": {
        "lat": 48.559046,
        "lon": -122.890647
      },
      "entry": {
        "lat": 48.559004,
        "lon": -122.890642
      }
    },
    {
      "slug": "odlin-county-park-south",
      "name": "Odlin County Park (South)",
      "region": "san-juan-islands",
      "type": "shore",
      "file": "regions/san-juan-islands/sites/odlin-county-park-south.md",
      "site": {
        "lat": 48.55822,
        "lon": -122.89585
      },
      "parking": {
        "lat": 48.557608,
        "lon": -122.89076
      },
      "entry": {
        "lat": 48.557338,
        "lon": -122.891666
      }
    },
    {
      "slug": "mercer-island-sunken-forest",
      "name": "Mercer Island Sunken Forest",
      "region": "washington-state-lakes",
      "type": "shore",
      "file": "regions/washington-state-lakes/sites/mercer-island-sunken-forest.md",
      "site": {
        "lat": 47.533165,
        "lon": -122.213904
      },
      "entry": {
        "lat": 47.533371,
        "lon": -122.214543
      },
      "parking": {
        "lat": 47.533386,
        "lon": -122.216313
      }
    },
    {
      "slug": "possession-point-fingers",
      "name": "Possession Point Fingers",
      "region": "puget-sound",
      "type": "shore",
      "file": "regions/puget-sound/sites/possession-point-fingers.md",
      "site": {
        "lat": 47.906648,
        "lon": -122.376215
      },
      "parking": {
        "lat": 47.908187,
        "lon": -122.377535
      },
      "entry": {
        "lat": 47.906997,
        "lon": -122.376733
      }
    }
  ]
};
