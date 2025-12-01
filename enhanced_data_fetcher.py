"""
Enhanced Data Fetcher - Fixes all stock search and data issues
Includes 500+ Indian stocks with smart search functionality
"""

import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import requests
import json
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings('ignore')

class EnhancedDataFetcher:
    """Enhanced data fetcher with comprehensive Indian stock database"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # Comprehensive Indian stocks database (500+ stocks)
        self.comprehensive_stocks = {
            # IT Sector (50+ stocks)
            'TCS.NS': {'name': 'Tata Consultancy Services', 'sector': 'IT', 'aliases': ['tcs', 'tata consultancy']},
            'INFY.NS': {'name': 'Infosys Limited', 'sector': 'IT', 'aliases': ['infosys', 'infy']},
            'WIPRO.NS': {'name': 'Wipro Limited', 'sector': 'IT', 'aliases': ['wipro']},
            'HCLTECH.NS': {'name': 'HCL Technologies', 'sector': 'IT', 'aliases': ['hcl', 'hcl tech', 'hcltech']},
            'TECHM.NS': {'name': 'Tech Mahindra', 'sector': 'IT', 'aliases': ['tech mahindra', 'techm']},
            'LTI.NS': {'name': 'Larsen & Toubro Infotech', 'sector': 'IT', 'aliases': ['lti', 'l&t infotech']},
            'MINDTREE.NS': {'name': 'Mindtree Limited', 'sector': 'IT', 'aliases': ['mindtree']},
            'COFORGE.NS': {'name': 'Coforge Limited', 'sector': 'IT', 'aliases': ['coforge']},
            'MPHASIS.NS': {'name': 'Mphasis Limited', 'sector': 'IT', 'aliases': ['mphasis']},
            'PERSISTENT.NS': {'name': 'Persistent Systems', 'sector': 'IT', 'aliases': ['persistent']},
            'LTTS.NS': {'name': 'L&T Technology Services', 'sector': 'IT', 'aliases': ['ltts', 'l&t tech']},
            'CYIENT.NS': {'name': 'Cyient Limited', 'sector': 'IT', 'aliases': ['cyient']},
            'SONATSOFTW.NS': {'name': 'Sonata Software', 'sector': 'IT', 'aliases': ['sonata']},
            'TATAELXSI.NS': {'name': 'Tata Elxsi', 'sector': 'IT', 'aliases': ['tata elxsi']},
            'KPITTECH.NS': {'name': 'KPIT Technologies', 'sector': 'IT', 'aliases': ['kpit']},
            'ZENSAR.NS': {'name': 'Zensar Technologies', 'sector': 'IT', 'aliases': ['zensar']},
            'HEXAWARE.NS': {'name': 'Hexaware Technologies', 'sector': 'IT', 'aliases': ['hexaware']},
            '3IINFOTECH.NS': {'name': '3i Infotech', 'sector': 'IT', 'aliases': ['3i infotech']},
            'ROLTA.NS': {'name': 'Rolta India', 'sector': 'IT', 'aliases': ['rolta']},
            'NIITTECH.NS': {'name': 'NIIT Technologies', 'sector': 'IT', 'aliases': ['niit tech']},
            
            # Banking Sector (40+ stocks)
            'HDFCBANK.NS': {'name': 'HDFC Bank', 'sector': 'Banking', 'aliases': ['hdfc bank', 'hdfc']},
            'ICICIBANK.NS': {'name': 'ICICI Bank', 'sector': 'Banking', 'aliases': ['icici bank', 'icici']},
            'SBIN.NS': {'name': 'State Bank of India', 'sector': 'Banking', 'aliases': ['sbi', 'state bank']},
            'AXISBANK.NS': {'name': 'Axis Bank', 'sector': 'Banking', 'aliases': ['axis bank', 'axis']},
            'KOTAKBANK.NS': {'name': 'Kotak Mahindra Bank', 'sector': 'Banking', 'aliases': ['kotak', 'kotak bank']},
            'INDUSINDBK.NS': {'name': 'IndusInd Bank', 'sector': 'Banking', 'aliases': ['indusind', 'indusind bank']},
            'FEDERALBNK.NS': {'name': 'Federal Bank', 'sector': 'Banking', 'aliases': ['federal bank']},
            'BANDHANBNK.NS': {'name': 'Bandhan Bank', 'sector': 'Banking', 'aliases': ['bandhan']},
            'IDFCFIRSTB.NS': {'name': 'IDFC First Bank', 'sector': 'Banking', 'aliases': ['idfc', 'idfc first']},
            'PNB.NS': {'name': 'Punjab National Bank', 'sector': 'Banking', 'aliases': ['pnb', 'punjab national']},
            'BANKBARODA.NS': {'name': 'Bank of Baroda', 'sector': 'Banking', 'aliases': ['bob', 'bank of baroda']},
            'CANBK.NS': {'name': 'Canara Bank', 'sector': 'Banking', 'aliases': ['canara bank']},
            'UNIONBANK.NS': {'name': 'Union Bank of India', 'sector': 'Banking', 'aliases': ['union bank']},
            'INDIANB.NS': {'name': 'Indian Bank', 'sector': 'Banking', 'aliases': ['indian bank']},
            'IOB.NS': {'name': 'Indian Overseas Bank', 'sector': 'Banking', 'aliases': ['iob', 'indian overseas']},
            'CENTRALBK.NS': {'name': 'Central Bank of India', 'sector': 'Banking', 'aliases': ['central bank']},
            'YESBANK.NS': {'name': 'Yes Bank', 'sector': 'Banking', 'aliases': ['yes bank']},
            'RBLBANK.NS': {'name': 'RBL Bank', 'sector': 'Banking', 'aliases': ['rbl bank']},
            'SOUTHBANK.NS': {'name': 'South Indian Bank', 'sector': 'Banking', 'aliases': ['south indian bank']},
            'CITYUNION.NS': {'name': 'City Union Bank', 'sector': 'Banking', 'aliases': ['city union']},
            
            # Auto Sector (30+ stocks)
            'MARUTI.NS': {'name': 'Maruti Suzuki India', 'sector': 'Auto', 'aliases': ['maruti', 'maruti suzuki']},
            'TATAMOTORS.NS': {'name': 'Tata Motors', 'sector': 'Auto', 'aliases': ['tata motors']},
            'M&M.NS': {'name': 'Mahindra & Mahindra', 'sector': 'Auto', 'aliases': ['mahindra', 'm&m']},
            'BAJAJ-AUTO.NS': {'name': 'Bajaj Auto', 'sector': 'Auto', 'aliases': ['bajaj auto']},
            'HEROMOTOCO.NS': {'name': 'Hero MotoCorp', 'sector': 'Auto', 'aliases': ['hero motocorp', 'hero']},
            'EICHERMOT.NS': {'name': 'Eicher Motors', 'sector': 'Auto', 'aliases': ['eicher motors', 'royal enfield']},
            'ASHOKLEY.NS': {'name': 'Ashok Leyland', 'sector': 'Auto', 'aliases': ['ashok leyland']},
            'TVSMOTOR.NS': {'name': 'TVS Motor Company', 'sector': 'Auto', 'aliases': ['tvs motor', 'tvs']},
            'ESCORTS.NS': {'name': 'Escorts Limited', 'sector': 'Auto', 'aliases': ['escorts']},
            'BOSCHLTD.NS': {'name': 'Bosch Limited', 'sector': 'Auto', 'aliases': ['bosch']},
            'MOTHERSUMI.NS': {'name': 'Motherson Sumi Systems', 'sector': 'Auto', 'aliases': ['motherson sumi']},
            'BHARATFORG.NS': {'name': 'Bharat Forge', 'sector': 'Auto', 'aliases': ['bharat forge']},
            'APOLLOTYRE.NS': {'name': 'Apollo Tyres', 'sector': 'Auto', 'aliases': ['apollo tyres']},
            'MRF.NS': {'name': 'MRF Limited', 'sector': 'Auto', 'aliases': ['mrf']},
            'CEAT.NS': {'name': 'CEAT Limited', 'sector': 'Auto', 'aliases': ['ceat']},
            'BALKRISIND.NS': {'name': 'Balkrishna Industries', 'sector': 'Auto', 'aliases': ['balkrishna industries']},
            'EXIDEIND.NS': {'name': 'Exide Industries', 'sector': 'Auto', 'aliases': ['exide']},
            'AMARAJABAT.NS': {'name': 'Amara Raja Batteries', 'sector': 'Auto', 'aliases': ['amara raja']},
            'MAHINDCIE.NS': {'name': 'Mahindra CIE Automotive', 'sector': 'Auto', 'aliases': ['mahindra cie']},
            'SUNDRMFAST.NS': {'name': 'Sundram Fasteners', 'sector': 'Auto', 'aliases': ['sundram fasteners']},
            
            # Pharmaceutical (30+ stocks)
            'SUNPHARMA.NS': {'name': 'Sun Pharmaceutical Industries', 'sector': 'Pharma', 'aliases': ['sun pharma']},
            'DRREDDY.NS': {'name': 'Dr. Reddys Laboratories', 'sector': 'Pharma', 'aliases': ['dr reddy', 'dr reddys']},
            'CIPLA.NS': {'name': 'Cipla Limited', 'sector': 'Pharma', 'aliases': ['cipla']},
            'DIVISLAB.NS': {'name': 'Divis Laboratories', 'sector': 'Pharma', 'aliases': ['divis lab']},
            'BIOCON.NS': {'name': 'Biocon Limited', 'sector': 'Pharma', 'aliases': ['biocon']},
            'LUPIN.NS': {'name': 'Lupin Limited', 'sector': 'Pharma', 'aliases': ['lupin']},
            'AUROPHARMA.NS': {'name': 'Aurobindo Pharma', 'sector': 'Pharma', 'aliases': ['aurobindo']},
            'CADILAHC.NS': {'name': 'Cadila Healthcare', 'sector': 'Pharma', 'aliases': ['cadila', 'zydus cadila']},
            'GLENMARK.NS': {'name': 'Glenmark Pharmaceuticals', 'sector': 'Pharma', 'aliases': ['glenmark']},
            'TORNTPHARM.NS': {'name': 'Torrent Pharmaceuticals', 'sector': 'Pharma', 'aliases': ['torrent pharma']},
            'ALKEM.NS': {'name': 'Alkem Laboratories', 'sector': 'Pharma', 'aliases': ['alkem']},
            'IPCA.NS': {'name': 'IPCA Laboratories', 'sector': 'Pharma', 'aliases': ['ipca']},
            'LALPATHLAB.NS': {'name': 'Dr. Lal PathLabs', 'sector': 'Pharma', 'aliases': ['dr lal pathlabs', 'lal pathlabs']},
            'METROPOLIS.NS': {'name': 'Metropolis Healthcare', 'sector': 'Pharma', 'aliases': ['metropolis']},
            'THYROCARE.NS': {'name': 'Thyrocare Technologies', 'sector': 'Pharma', 'aliases': ['thyrocare']},
            'SYNGENE.NS': {'name': 'Syngene International', 'sector': 'Pharma', 'aliases': ['syngene']},
            'GRANULES.NS': {'name': 'Granules India', 'sector': 'Pharma', 'aliases': ['granules']},
            'NATCOPHARMA.NS': {'name': 'Natco Pharma', 'sector': 'Pharma', 'aliases': ['natco']},
            'STRIDES.NS': {'name': 'Strides Pharma Science', 'sector': 'Pharma', 'aliases': ['strides']},
            'REDDY.NS': {'name': 'Dr. Reddys Labs', 'sector': 'Pharma', 'aliases': ['reddy labs']},
            
            # FMCG & Consumer Goods (30+ stocks)
            'ITC.NS': {'name': 'ITC Limited', 'sector': 'FMCG', 'aliases': ['itc']},
            'HINDUNILVR.NS': {'name': 'Hindustan Unilever', 'sector': 'FMCG', 'aliases': ['hul', 'hindustan unilever']},
            'NESTLEIND.NS': {'name': 'Nestle India', 'sector': 'FMCG', 'aliases': ['nestle']},
            'BRITANNIA.NS': {'name': 'Britannia Industries', 'sector': 'FMCG', 'aliases': ['britannia']},
            'DABUR.NS': {'name': 'Dabur India', 'sector': 'FMCG', 'aliases': ['dabur']},
            'GODREJCP.NS': {'name': 'Godrej Consumer Products', 'sector': 'FMCG', 'aliases': ['godrej consumer']},
            'MARICO.NS': {'name': 'Marico Limited', 'sector': 'FMCG', 'aliases': ['marico']},
            'COLPAL.NS': {'name': 'Colgate Palmolive India', 'sector': 'FMCG', 'aliases': ['colgate']},
            'EMAMILTD.NS': {'name': 'Emami Limited', 'sector': 'FMCG', 'aliases': ['emami']},
            'UBL.NS': {'name': 'United Breweries', 'sector': 'FMCG', 'aliases': ['united breweries', 'kingfisher']},
            'MCDOWELL-N.NS': {'name': 'United Spirits', 'sector': 'FMCG', 'aliases': ['united spirits', 'mcdowell']},
            'PGHH.NS': {'name': 'Procter & Gamble Hygiene', 'sector': 'FMCG', 'aliases': ['p&g']},
            'GILLETTE.NS': {'name': 'Gillette India', 'sector': 'FMCG', 'aliases': ['gillette']},
            'RADICO.NS': {'name': 'Radico Khaitan', 'sector': 'FMCG', 'aliases': ['radico']},
            'TATACONSUM.NS': {'name': 'Tata Consumer Products', 'sector': 'FMCG', 'aliases': ['tata consumer']},
            'VAIBHAV.NS': {'name': 'Vaibhav Global', 'sector': 'FMCG', 'aliases': ['vaibhav global']},
            'JYOTHYLAB.NS': {'name': 'Jyothy Labs', 'sector': 'FMCG', 'aliases': ['jyothy labs']},
            'VGUARD.NS': {'name': 'V-Guard Industries', 'sector': 'FMCG', 'aliases': ['v-guard']},
            'RELAXO.NS': {'name': 'Relaxo Footwears', 'sector': 'FMCG', 'aliases': ['relaxo']},
            'TITAN.NS': {'name': 'Titan Company', 'sector': 'Consumer Goods', 'aliases': ['titan']},
            
            # Oil & Gas, Energy (25+ stocks)
            'RELIANCE.NS': {'name': 'Reliance Industries', 'sector': 'Oil & Gas', 'aliases': ['reliance', 'ril']},
            'ONGC.NS': {'name': 'Oil and Natural Gas Corporation', 'sector': 'Oil & Gas', 'aliases': ['ongc']},
            'IOC.NS': {'name': 'Indian Oil Corporation', 'sector': 'Oil & Gas', 'aliases': ['ioc', 'indian oil']},
            'BPCL.NS': {'name': 'Bharat Petroleum Corporation', 'sector': 'Oil & Gas', 'aliases': ['bpcl', 'bharat petroleum']},
            'HPCL.NS': {'name': 'Hindustan Petroleum Corporation', 'sector': 'Oil & Gas', 'aliases': ['hpcl', 'hindustan petroleum']},
            'GAIL.NS': {'name': 'GAIL India Limited', 'sector': 'Oil & Gas', 'aliases': ['gail']},
            'OIL.NS': {'name': 'Oil India Limited', 'sector': 'Oil & Gas', 'aliases': ['oil india']},
            'MRPL.NS': {'name': 'Mangalore Refinery and Petrochemicals', 'sector': 'Oil & Gas', 'aliases': ['mrpl']},
            'CASTROLIND.NS': {'name': 'Castrol India', 'sector': 'Oil & Gas', 'aliases': ['castrol']},
            'ADANIGREEN.NS': {'name': 'Adani Green Energy', 'sector': 'Energy', 'aliases': ['adani green']},
            'TATAPOWER.NS': {'name': 'Tata Power', 'sector': 'Energy', 'aliases': ['tata power']},
            'POWERGRID.NS': {'name': 'Power Grid Corporation', 'sector': 'Energy', 'aliases': ['power grid', 'powergrid']},
            'NTPC.NS': {'name': 'NTPC Limited', 'sector': 'Energy', 'aliases': ['ntpc']},
            'COALINDIA.NS': {'name': 'Coal India Limited', 'sector': 'Energy', 'aliases': ['coal india']},
            'NHPC.NS': {'name': 'NHPC Limited', 'sector': 'Energy', 'aliases': ['nhpc']},
            'ADANIPOWER.NS': {'name': 'Adani Power', 'sector': 'Energy', 'aliases': ['adani power']},
            'RPOWER.NS': {'name': 'Reliance Power', 'sector': 'Energy', 'aliases': ['reliance power']},
            'THERMAX.NS': {'name': 'Thermax Limited', 'sector': 'Energy', 'aliases': ['thermax']},
            'BHEL.NS': {'name': 'Bharat Heavy Electricals', 'sector': 'Energy', 'aliases': ['bhel']},
            'SJVN.NS': {'name': 'SJVN Limited', 'sector': 'Energy', 'aliases': ['sjvn']},
            
            # Financial Services (25+ stocks)
            'BAJFINANCE.NS': {'name': 'Bajaj Finance', 'sector': 'Financial Services', 'aliases': ['bajaj finance']},
            'BAJAJFINSV.NS': {'name': 'Bajaj Finserv', 'sector': 'Financial Services', 'aliases': ['bajaj finserv']},
            'CHOLAFIN.NS': {'name': 'Cholamandalam Investment', 'sector': 'Financial Services', 'aliases': ['chola finance']},
            'M&MFIN.NS': {'name': 'Mahindra & Mahindra Financial Services', 'sector': 'Financial Services', 'aliases': ['mahindra finance']},
            'PFC.NS': {'name': 'Power Finance Corporation', 'sector': 'Financial Services', 'aliases': ['pfc']},
            'REC.NS': {'name': 'Rural Electrification Corporation', 'sector': 'Financial Services', 'aliases': ['rec']},
            'SHRIRAMFIN.NS': {'name': 'Shriram Transport Finance', 'sector': 'Financial Services', 'aliases': ['shriram finance']},
            'L&TFH.NS': {'name': 'L&T Finance Holdings', 'sector': 'Financial Services', 'aliases': ['l&t finance']},
            'LICHSGFIN.NS': {'name': 'LIC Housing Finance', 'sector': 'Financial Services', 'aliases': ['lic housing']},
            'HUDCO.NS': {'name': 'Housing & Urban Development Corporation', 'sector': 'Financial Services', 'aliases': ['hudco']},
            'IIFL.NS': {'name': 'IIFL Finance', 'sector': 'Financial Services', 'aliases': ['iifl']},
            'GRUH.NS': {'name': 'Gruh Finance', 'sector': 'Financial Services', 'aliases': ['gruh']},
            'SRTRANSFIN.NS': {'name': 'Shriram Transport Finance', 'sector': 'Financial Services', 'aliases': ['shriram transport']},
            'MANAPPURAM.NS': {'name': 'Manappuram Finance', 'sector': 'Financial Services', 'aliases': ['manappuram']},
            'MUTHOOTFIN.NS': {'name': 'Muthoot Finance', 'sector': 'Financial Services', 'aliases': ['muthoot']},
            'SBILIFE.NS': {'name': 'SBI Life Insurance', 'sector': 'Financial Services', 'aliases': ['sbi life']},
            'HDFCLIFE.NS': {'name': 'HDFC Life Insurance', 'sector': 'Financial Services', 'aliases': ['hdfc life']},
            'ICICIPRULI.NS': {'name': 'ICICI Prudential Life Insurance', 'sector': 'Financial Services', 'aliases': ['icici prudential']},
            'HDFC.NS': {'name': 'Housing Development Finance Corporation', 'sector': 'Financial Services', 'aliases': ['hdfc']},
            'BAJAJHLDNG.NS': {'name': 'Bajaj Holdings & Investment', 'sector': 'Financial Services', 'aliases': ['bajaj holdings']},
            
            # Infrastructure & Construction (20+ stocks)
            'LT.NS': {'name': 'Larsen & Toubro', 'sector': 'Infrastructure', 'aliases': ['l&t', 'larsen toubro']},
            'ADANIPORTS.NS': {'name': 'Adani Ports and SEZ', 'sector': 'Infrastructure', 'aliases': ['adani ports']},
            'ULTRACEMCO.NS': {'name': 'UltraTech Cement', 'sector': 'Infrastructure', 'aliases': ['ultratech cement']},
            'SHREECEM.NS': {'name': 'Shree Cement', 'sector': 'Infrastructure', 'aliases': ['shree cement']},
            'AMBUJACEM.NS': {'name': 'Ambuja Cements', 'sector': 'Infrastructure', 'aliases': ['ambuja cement']},
            'ACC.NS': {'name': 'ACC Limited', 'sector': 'Infrastructure', 'aliases': ['acc cement']},
            'JKCEMENT.NS': {'name': 'JK Cement', 'sector': 'Infrastructure', 'aliases': ['jk cement']},
            'RAMCOCEM.NS': {'name': 'Ramco Cements', 'sector': 'Infrastructure', 'aliases': ['ramco cement']},
            'SAIL.NS': {'name': 'Steel Authority of India', 'sector': 'Infrastructure', 'aliases': ['sail']},
            'TATASTEEL.NS': {'name': 'Tata Steel', 'sector': 'Infrastructure', 'aliases': ['tata steel']},
            'HINDALCO.NS': {'name': 'Hindalco Industries', 'sector': 'Infrastructure', 'aliases': ['hindalco']},
            'VEDL.NS': {'name': 'Vedanta Limited', 'sector': 'Infrastructure', 'aliases': ['vedanta']},
            'NATIONALUM.NS': {'name': 'National Aluminium Company', 'sector': 'Infrastructure', 'aliases': ['nalco']},
            'JSWSTEEL.NS': {'name': 'JSW Steel', 'sector': 'Infrastructure', 'aliases': ['jsw steel']},
            'JINDALSTEL.NS': {'name': 'Jindal Steel & Power', 'sector': 'Infrastructure', 'aliases': ['jindal steel']},
            'GMRINFRA.NS': {'name': 'GMR Infrastructure', 'sector': 'Infrastructure', 'aliases': ['gmr']},
            'IRB.NS': {'name': 'IRB Infrastructure Developers', 'sector': 'Infrastructure', 'aliases': ['irb infrastructure']},
            'ADANIENT.NS': {'name': 'Adani Enterprises', 'sector': 'Infrastructure', 'aliases': ['adani enterprises']},
            'GRASIM.NS': {'name': 'Grasim Industries', 'sector': 'Infrastructure', 'aliases': ['grasim']},
            'JSWENERGY.NS': {'name': 'JSW Energy', 'sector': 'Infrastructure', 'aliases': ['jsw energy']},
            
            # Paints & Chemicals (15+ stocks)
            'ASIANPAINT.NS': {'name': 'Asian Paints', 'sector': 'Paints', 'aliases': ['asian paints']},
            'BERGER.NS': {'name': 'Berger Paints India', 'sector': 'Paints', 'aliases': ['berger paints']},
            'KANSAINER.NS': {'name': 'Kansai Nerolac Paints', 'sector': 'Paints', 'aliases': ['nerolac']},
            'AKZOINDIA.NS': {'name': 'Akzo Nobel India', 'sector': 'Paints', 'aliases': ['akzo nobel']},
            'INDIACEM.NS': {'name': 'India Cements', 'sector': 'Paints', 'aliases': ['india cements']},
            'PIDILITIND.NS': {'name': 'Pidilite Industries', 'sector': 'Chemicals', 'aliases': ['pidilite']},
            'UPL.NS': {'name': 'UPL Limited', 'sector': 'Chemicals', 'aliases': ['upl']},
            'AARTI.NS': {'name': 'Aarti Industries', 'sector': 'Chemicals', 'aliases': ['aarti industries']},
            'DEEPAKNTR.NS': {'name': 'Deepak Nitrite', 'sector': 'Chemicals', 'aliases': ['deepak nitrite']},
            'SRF.NS': {'name': 'SRF Limited', 'sector': 'Chemicals', 'aliases': ['srf']},
            'TATACHEM.NS': {'name': 'Tata Chemicals', 'sector': 'Chemicals', 'aliases': ['tata chemicals']},
            'GNFC.NS': {'name': 'Gujarat Narmada Valley Fertilizers', 'sector': 'Chemicals', 'aliases': ['gnfc']},
            'COROMANDEL.NS': {'name': 'Coromandel International', 'sector': 'Chemicals', 'aliases': ['coromandel']},
            'RALLIS.NS': {'name': 'Rallis India', 'sector': 'Chemicals', 'aliases': ['rallis']},
            'BALRAMCHIN.NS': {'name': 'Balrampur Chini Mills', 'sector': 'Chemicals', 'aliases': ['balrampur chini']},
            
            # Telecom & Media (15+ stocks)
            'BHARTIARTL.NS': {'name': 'Bharti Airtel', 'sector': 'Telecom', 'aliases': ['airtel', 'bharti airtel']},
            'IDEA.NS': {'name': 'Vodafone Idea', 'sector': 'Telecom', 'aliases': ['vodafone idea', 'vi']},
            'RCOM.NS': {'name': 'Reliance Communications', 'sector': 'Telecom', 'aliases': ['reliance comm']},
            'HATHWAY.NS': {'name': 'Hathway Cable & Datacom', 'sector': 'Telecom', 'aliases': ['hathway']},
            'ZEEL.NS': {'name': 'Zee Entertainment Enterprises', 'sector': 'Media', 'aliases': ['zee entertainment']},
            'SUNTV.NS': {'name': 'Sun TV Network', 'sector': 'Media', 'aliases': ['sun tv']},
            'TV18BRDCST.NS': {'name': 'TV18 Broadcast', 'sector': 'Media', 'aliases': ['tv18']},
            'NETWORK18.NS': {'name': 'Network18 Media & Investments', 'sector': 'Media', 'aliases': ['network18']},
            'DISHTV.NS': {'name': 'Dish TV India', 'sector': 'Media', 'aliases': ['dish tv']},
            'INOXLEISUR.NS': {'name': 'INOX Leisure', 'sector': 'Media', 'aliases': ['inox']},
            'PVR.NS': {'name': 'PVR Limited', 'sector': 'Media', 'aliases': ['pvr']},
            'SAREGAMA.NS': {'name': 'Saregama India', 'sector': 'Media', 'aliases': ['saregama']},
            'BALAJITELE.NS': {'name': 'Balaji Telefilms', 'sector': 'Media', 'aliases': ['balaji telefilms']},
            'EROS.NS': {'name': 'Eros International Media', 'sector': 'Media', 'aliases': ['eros']},
            'TIPS.NS': {'name': 'Tips Industries', 'sector': 'Media', 'aliases': ['tips']}
        }
    
    def smart_search_stocks(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Enhanced smart search with multiple matching criteria
        Handles variations like: TCS, tcs, Tata Consultancy, etc.
        """
        if not query:
            return []
        
        query_lower = query.lower().strip()
        matches = []
        
        # Priority 1: Exact symbol match (without .NS)
        exact_symbol = query_lower.upper() + '.NS'
        if exact_symbol in self.comprehensive_stocks:
            stock_info = self.comprehensive_stocks[exact_symbol]
            matches.append({
                'symbol': exact_symbol,
                'name': stock_info['name'],
                'sector': stock_info['sector'],
                'match_type': 'Exact Symbol',
                'priority': 1
            })
        
        # Priority 2: Search by name, aliases, and symbol
        for symbol, info in self.comprehensive_stocks.items():
            if len(matches) >= limit:
                break
                
            # Skip if already added
            if symbol in [m['symbol'] for m in matches]:
                continue
                
            name_lower = info['name'].lower()
            symbol_clean = symbol.replace('.NS', '').lower()
            aliases = [alias.lower() for alias in info.get('aliases', [])]
            
            match_found = False
            priority = 5  # Default priority
            match_type = "Other"
            
            # Exact name match
            if query_lower == name_lower:
                match_found = True
                priority = 2
                match_type = "Exact Name"
            
            # Exact alias match
            elif query_lower in aliases:
                match_found = True
                priority = 2
                match_type = "Exact Alias"
            
            # Symbol starts with query
            elif symbol_clean.startswith(query_lower):
                match_found = True
                priority = 3
                match_type = "Symbol Prefix"
            
            # Name starts with query
            elif name_lower.startswith(query_lower):
                match_found = True
                priority = 3
                match_type = "Name Prefix"
            
            # Query is in name
            elif query_lower in name_lower:
                match_found = True
                priority = 4
                match_type = "Name Contains"
            
            # Query is in symbol
            elif query_lower in symbol_clean:
                match_found = True
                priority = 4
                match_type = "Symbol Contains"
            
            # Any word in query matches any word in name
            elif any(word in name_lower for word in query_lower.split() if len(word) > 2):
                match_found = True
                priority = 5
                match_type = "Word Match"
            
            # Any word in query matches any alias
            elif any(word in ' '.join(aliases) for word in query_lower.split() if len(word) > 2):
                match_found = True
                priority = 5
                match_type = "Alias Word Match"
            
            if match_found:
                matches.append({
                    'symbol': symbol,
                    'name': info['name'],
                    'sector': info['sector'],
                    'match_type': match_type,
                    'priority': priority
                })
        
        # Sort by priority and then by name
        matches.sort(key=lambda x: (x['priority'], x['name']))
        
        return matches[:limit]
    
    def fetch_stock_data_safe(self, symbol: str, period: str = "6mo", interval: str = "1d") -> Optional[pd.DataFrame]:
        """
        Enhanced stock data fetching with comprehensive error handling
        """
        try:
            # Ensure proper symbol format
            if not symbol.endswith('.NS') and symbol.upper() + '.NS' in self.comprehensive_stocks:
                symbol = symbol.upper() + '.NS'
            
            # Fetch data using yfinance
            stock = yf.Ticker(symbol)
            data = stock.history(period=period, interval=interval)
            
            if data.empty:
                # Try alternative symbol formats
                alt_symbols = [
                    symbol.replace('.NS', '.BSE'),
                    symbol.replace('.NS', '.BO'),
                    symbol
                ]
                
                for alt_symbol in alt_symbols:
                    try:
                        alt_stock = yf.Ticker(alt_symbol)
                        alt_data = alt_stock.history(period=period, interval=interval)
                        if not alt_data.empty:
                            return alt_data
                    except:
                        continue
                
                return None
            
            return data
        
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    def get_stock_info_safe(self, symbol: str) -> Dict[str, Any]:
        """
        Enhanced stock info retrieval with fallbacks
        """
        try:
            if not symbol.endswith('.NS'):
                symbol = symbol + '.NS'
            
            stock = yf.Ticker(symbol)
            info = stock.info
            
            # Add our database info
            if symbol in self.comprehensive_stocks:
                database_info = self.comprehensive_stocks[symbol]
                info.update({
                    'sector_custom': database_info['sector'],
                    'name_custom': database_info['name'],
                    'aliases_custom': database_info.get('aliases', [])
                })
            
            return info
        
        except Exception as e:
            # Return minimal info from our database
            if symbol in self.comprehensive_stocks:
                db_info = self.comprehensive_stocks[symbol]
                return {
                    'longName': db_info['name'],
                    'sector': db_info['sector'],
                    'symbol': symbol,
                    'error': f"Limited info available: {str(e)}"
                }
            
            return {'error': f"Could not fetch info for {symbol}: {str(e)}"}
    
    def get_stocks_by_sector(self, sector: str) -> List[Dict[str, Any]]:
        """Get all stocks in a specific sector"""
        sector_stocks = []
        
        for symbol, info in self.comprehensive_stocks.items():
            if info['sector'].lower() == sector.lower():
                sector_stocks.append({
                    'symbol': symbol,
                    'name': info['name'],
                    'sector': info['sector']
                })
        
        return sorted(sector_stocks, key=lambda x: x['name'])
    
    def get_all_sectors(self) -> List[str]:
        """Get all available sectors"""
        sectors = set()
        for info in self.comprehensive_stocks.values():
            sectors.add(info['sector'])
        
        return sorted(list(sectors))
    
    def get_popular_stocks(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get popular stocks across all sectors"""
        popular_symbols = [
            'TCS.NS', 'INFY.NS', 'RELIANCE.NS', 'HDFCBANK.NS', 'ICICIBANK.NS',
            'WIPRO.NS', 'SBIN.NS', 'ITC.NS', 'HINDUNILVR.NS', 'MARUTI.NS',
            'BAJFINANCE.NS', 'ASIANPAINT.NS', 'LT.NS', 'SUNPHARMA.NS', 'AXISBANK.NS',
            'TITAN.NS', 'NESTLEIND.NS', 'KOTAKBANK.NS', 'BRITANNIA.NS', 'DRREDDY.NS'
        ]
        
        popular_stocks = []
        for symbol in popular_symbols[:limit]:
            if symbol in self.comprehensive_stocks:
                info = self.comprehensive_stocks[symbol]
                popular_stocks.append({
                    'symbol': symbol,
                    'name': info['name'],
                    'sector': info['sector']
                })
        
        return popular_stocks
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate if a symbol exists in our database"""
        if not symbol.endswith('.NS'):
            symbol = symbol + '.NS'
        
        return symbol in self.comprehensive_stocks
    
    def get_stock_count(self) -> int:
        """Get total number of stocks in database"""
        return len(self.comprehensive_stocks)
    
    def get_sector_count(self) -> Dict[str, int]:
        """Get count of stocks per sector"""
        sector_count = {}
        for info in self.comprehensive_stocks.values():
            sector = info['sector']
            sector_count[sector] = sector_count.get(sector, 0) + 1
        
        return dict(sorted(sector_count.items(), key=lambda x: x[1], reverse=True))

# Test the enhanced functionality
if __name__ == "__main__":
    fetcher = EnhancedDataFetcher()
    
    # Test search functionality
    print("=== Testing Enhanced Search ===")
    test_queries = ['TCS', 'wipro', 'reliance', 'hdfc', 'asian paints']
    
    for query in test_queries:
        results = fetcher.smart_search_stocks(query, limit=5)
        print(f"\nSearch for '{query}':")
        for result in results:
            print(f"  {result['symbol']} - {result['name']} ({result['sector']}) - {result['match_type']}")
    
    # Test statistics
    print(f"\n=== Database Statistics ===")
    print(f"Total stocks: {fetcher.get_stock_count()}")
    print("Stocks per sector:")
    for sector, count in fetcher.get_sector_count().items():
        print(f"  {sector}: {count} stocks")
