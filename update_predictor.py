"""
Complete update for real_time_predictor.py
"""

import os

script_dir = os.path.dirname(os.path.abspath(__file__))
impl_dir = os.path.join(script_dir, 'implementaion')

PREDICTOR_CODE = '''"""
Real-Time Prediction Engine with ALL Aadhaar Patterns
"""

import pandas as pd
from datetime import datetime, timedelta
import os

class RealTimePredictor:
    """Predict future anomaly spikes based on real-world patterns"""
    
    def __init__(self):
        self.event_calendar = self._create_event_calendar()
        
    def _create_event_calendar(self):
        """Create comprehensive event calendar"""
        current_year = datetime.now().year
        events = []
        
        # 1. SCHOOL ADMISSION SEASON (MARCH-JUNE) - BIGGEST PEAK
        events.append({
            'event_type': 'school_admission',
            'name': 'School Admission Season',
            'start_date': datetime(current_year, 3, 1),
            'end_date': datetime(current_year, 6, 30),
            'peak_date': datetime(current_year, 4, 15),
            'volume_multiplier': 2.5,
            'priority': 'CRITICAL',
            'description': 'Parents update children biometrics/address for new school enrollments',
            'applies_to': 'ALL_REGIONS',
            'confidence': 0.95
        })
        
        # 2. FINANCIAL YEAR END (MARCH) - DBT RUSH
        events.append({
            'event_type': 'financial_year',
            'name': 'Financial Year End - DBT Rush',
            'start_date': datetime(current_year, 3, 1),
            'end_date': datetime(current_year, 3, 31),
            'peak_date': datetime(current_year, 3, 25),
            'volume_multiplier': 2.0,
            'priority': 'CRITICAL',
            'description': 'Citizens ensure Aadhaar seeding for Direct Benefit Transfers (LPG, MGNREGA)',
            'applies_to': 'ALL_REGIONS',
            'confidence': 0.90
        })
        
        # 3. AGE 5 MANDATORY BIOMETRIC UPDATE
        events.append({
            'event_type': 'biometric_milestone',
            'name': 'Age 5 Mandatory Biometric Update',
            'start_date': datetime(current_year, 4, 1),
            'end_date': datetime(current_year, 6, 30),
            'peak_date': datetime(current_year, 5, 15),
            'volume_multiplier': 1.6,
            'priority': 'HIGH',
            'description': 'Children turning 5 need biometric update (free) for school entry',
            'applies_to': 'ALL_REGIONS',
            'confidence': 0.85
        })
        
        # 4. AGE 15 MANDATORY BIOMETRIC UPDATE
        events.append({
            'event_type': 'biometric_milestone',
            'name': 'Age 15 Mandatory Biometric Update',
            'start_date': datetime(current_year, 4, 1),
            'end_date': datetime(current_year, 6, 30),
            'peak_date': datetime(current_year, 5, 1),
            'volume_multiplier': 1.4,
            'priority': 'MEDIUM',
            'description': 'Teenagers turning 15 need biometric update for secondary education',
            'applies_to': 'ALL_REGIONS',
            'confidence': 0.85
        })
        
        # 5. PAN-AADHAAR LINKING
        events.append({
            'event_type': 'scheme_deadline',
            'name': 'PAN-Aadhaar Linking Deadline',
            'start_date': datetime(current_year, 5, 15),
            'end_date': datetime(current_year, 6, 30),
            'peak_date': datetime(current_year, 6, 25),
            'volume_multiplier': 1.8,
            'priority': 'HIGH',
            'description': 'Taxpayers rush to link PAN with Aadhaar before deadline',
            'applies_to': 'ALL_REGIONS',
            'confidence': 0.80
        })
        
        # 6. RATION CARD SEEDING
        events.append({
            'event_type': 'scheme_deadline',
            'name': 'Ration Card Aadhaar Seeding',
            'start_date': datetime(current_year, 2, 1),
            'end_date': datetime(current_year, 3, 31),
            'peak_date': datetime(current_year, 3, 20),
            'volume_multiplier': 1.5,
            'priority': 'MEDIUM',
            'description': 'Beneficiaries seed Aadhaar for Public Distribution System benefits',
            'applies_to': 'ALL_REGIONS',
            'confidence': 0.75
        })
        
        # 7. ELECTIONS
        elections = [
            {'state': 'West Bengal', 'date': datetime(2026, 4, 15), 'voters': 60000000},
            {'state': 'Tamil Nadu', 'date': datetime(2026, 5, 10), 'voters': 50000000},
            {'state': 'Kerala', 'date': datetime(2026, 5, 20), 'voters': 21000000},
            {'state': 'Assam', 'date': datetime(2026, 4, 25), 'voters': 20000000}
        ]
        
        for election in elections:
            events.append({
                'event_type': 'election',
                'name': f"{election['state']} State Election",
                'start_date': election['date'] - timedelta(days=30),
                'end_date': election['date'] + timedelta(days=5),
                'peak_date': election['date'] - timedelta(days=15),
                'volume_multiplier': 1.7,
                'priority': 'HIGH',
                'description': f"Voter ID verification surge before {election['state']} election",
                'applies_to': election['state'],
                'confidence': 0.75
            })
        
        return pd.DataFrame(events)
    
    def get_all_predictions(self, region, historical_data=None):
        """Get comprehensive predictions for ANY region"""
        
        current_date = datetime.now()
        upcoming_events = []
        
        # Filter events for next 90 days
        for _, event in self.event_calendar.iterrows():
            days_until = (event['start_date'] - current_date).days
            
            # Check if event is upcoming (from -7 to +90 days)
            if -7 < days_until < 90:
                # Check if event applies to this region
                applies = (event['applies_to'] == 'ALL_REGIONS' or 
                          region.upper() in str(event['applies_to']).upper())
                
                if applies:
                    # Calculate volume estimate
                    baseline = 1000  # Default baseline
                    if historical_data is not None and len(historical_data) > 0:
                        region_data = historical_data[historical_data['region'] == region]
                        if len(region_data) > 0:
                            baseline = region_data['count'].mean()
                    
                    estimated_volume = int(baseline * event['volume_multiplier'])
                    
                    upcoming_events.append({
                        'event_name': event['name'],
                        'event_type': event['event_type'],
                        'spike_start': event['start_date'],
                        'spike_end': event['end_date'],
                        'peak_date': event['peak_date'],
                        'days_until_spike': max(0, days_until),
                        'volume_multiplier': event['volume_multiplier'],
                        'estimated_volume': max(estimated_volume, 500),
                        'baseline_volume': int(baseline),
                        'priority': event['priority'],
                        'description': event['description'],
                        'confidence': event['confidence'],
                        'recommended_action': self._get_action(event, days_until),
                        'urgency': self._get_urgency(days_until, event['priority'])
                    })
        
        # Sort by days until spike
        upcoming_events.sort(key=lambda x: x['days_until_spike'])
        
        return {
            'region': region,
            'predictions': upcoming_events,
            'total_predictions': len(upcoming_events),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def _get_action(self, event, days_until):
        """Generate recommended action"""
        if days_until < 7:
            return f"URGENT: Deploy additional resources immediately for {event['name']}"
        elif days_until < 15:
            return f"HIGH: Prepare infrastructure and staff for {event['name']}"
        elif days_until < 30:
            return f"Plan resource allocation for {event['name']}"
        else:
            return f"Monitor and prepare for {event['name']}"
    
    def _get_urgency(self, days_until, priority):
        """Calculate urgency level"""
        if days_until < 7 and priority == 'CRITICAL':
            return 'CRITICAL'
        elif days_until < 7:
            return 'HIGH'
        elif days_until < 15:
            return 'HIGH' if priority == 'CRITICAL' else 'MEDIUM'
        elif days_until < 30:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def get_monthly_multiplier(self, month):
        """Get volume multiplier for a specific month"""
        events_in_month = self.event_calendar[
            (self.event_calendar['start_date'].dt.month == month) |
            (self.event_calendar['peak_date'].dt.month == month)
        ]
        
        if len(events_in_month) == 0:
            return 1.0
        
        return events_in_month['volume_multiplier'].max()
'''

# Write the file
predictor_path = os.path.join(impl_dir, 'real_time_predictor.py')
with open(predictor_path, 'w', encoding='utf-8') as f:
    f.write(PREDICTOR_CODE)

print(f"✅ Updated {predictor_path}")
print(f"   File size: {len(PREDICTOR_CODE)} bytes")
print("\n🔄 Now restart Streamlit:")
print("   cd app")
print("   streamlit run dashboard_realtime.py")
