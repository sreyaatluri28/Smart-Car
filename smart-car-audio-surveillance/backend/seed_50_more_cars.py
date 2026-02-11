import sys
import os
sys.path.insert(0, '/app')

from sqlalchemy.orm import Session
from config.database import SessionLocal, engine
from models.car import Car
from models.user import User
import random

def seed_50_more_cars():
    db = SessionLocal()
    try:
        # Get existing car owners
        owners = db.query(User).filter(User.role == "car_owner").all()
        if not owners:
            print("No car owners found!")
            return
        
        # Diverse car data with 50 entries
        cars_data = [
            # Nissan fleet (5)
            {"vin": "3N1AB7AP5LY123456", "make": "Nissan", "model": "Leaf", "year": 2023, "color": "Electric Blue", "license_plate": "NSN-101", "location": "San Diego, CA", "subscription": "premium", "mileage": 8200},
            {"vin": "3N1AB7AP6LY123457", "make": "Nissan", "model": "Ariya", "year": 2024, "color": "Pearl White", "license_plate": "NSN-102", "location": "Sacramento, CA", "subscription": "standard", "mileage": 5400},
            {"vin": "5N1DR2MM4NC123458", "make": "Nissan", "model": "Pathfinder", "year": 2023, "color": "Scarlet Ember", "license_plate": "NSN-103", "location": "Fresno, CA", "subscription": "basic", "mileage": 18900},
            {"vin": "5N1DR2MM5NC123459", "make": "Nissan", "model": "Rogue", "year": 2023, "color": "Gun Metallic", "license_plate": "NSN-104", "location": "San Jose, CA", "subscription": "premium", "mileage": 12300},
            {"vin": "1N4BZ1CP3MC123460", "make": "Nissan", "model": "Maxima", "year": 2023, "color": "Deep Blue Pearl", "license_plate": "NSN-105", "location": "Oakland, CA", "subscription": "none", "mileage": 22100},
            
            # Hyundai fleet (5)
            {"vin": "5NPJE54G85H123461", "make": "Hyundai", "model": "Ioniq 5", "year": 2024, "color": "Cyber Gray", "license_plate": "HYN-201", "location": "Charlotte, NC", "subscription": "premium", "mileage": 6800},
            {"vin": "5NPJE54G86H123462", "make": "Hyundai", "model": "Kona Electric", "year": 2023, "color": "Pulse Red", "license_plate": "HYN-202", "location": "Raleigh, NC", "subscription": "standard", "mileage": 14200},
            {"vin": "KMHLN4AG5NU123463", "make": "Hyundai", "model": "Elantra", "year": 2023, "color": "Intense Blue", "license_plate": "HYN-203", "location": "Durham, NC", "subscription": "basic", "mileage": 19500},
            {"vin": "5NMS53AF4PH123464", "make": "Hyundai", "model": "Santa Fe", "year": 2023, "color": "Sierra Burgundy", "license_plate": "HYN-204", "location": "Greensboro, NC", "subscription": "premium", "mileage": 16700},
            {"vin": "KM8K53AG5MU123465", "make": "Hyundai", "model": "Tucson", "year": 2023, "color": "Amazon Gray", "license_plate": "HYN-205", "location": "Winston-Salem, NC", "subscription": "standard", "mileage": 21400},
            
            # Kia fleet (5)
            {"vin": "KNDPM3AC3N7123466", "make": "Kia", "model": "EV6", "year": 2024, "color": "Moonscape", "license_plate": "KIA-301", "location": "Nashville, TN", "subscription": "premium", "mileage": 7100},
            {"vin": "KNDCM3LD7N5123467", "make": "Kia", "model": "Niro EV", "year": 2023, "color": "Runway Red", "license_plate": "KIA-302", "location": "Memphis, TN", "subscription": "standard", "mileage": 13800},
            {"vin": "5XYP5DHC9MG123468", "make": "Kia", "model": "Sorento", "year": 2023, "color": "Snow White Pearl", "license_plate": "KIA-303", "location": "Knoxville, TN", "subscription": "basic", "mileage": 20100},
            {"vin": "KNDPM3AC4N7123469", "make": "Kia", "model": "Sportage", "year": 2023, "color": "Jungle Green", "license_plate": "KIA-304", "location": "Chattanooga, TN", "subscription": "premium", "mileage": 15300},
            {"vin": "3KPA24AD3ME123470", "make": "Kia", "model": "Stinger", "year": 2023, "color": "Micro Blue", "license_plate": "KIA-305", "location": "Clarksville, TN", "subscription": "none", "mileage": 24700},
            
            # Volkswagen fleet (5)
            {"vin": "1VWAA7A30LC123471", "make": "Volkswagen", "model": "ID.4", "year": 2024, "color": "Kings Red Metallic", "license_plate": "VW-401", "location": "Milwaukee, WI", "subscription": "premium", "mileage": 5900},
            {"vin": "3VWC57BU7MM123472", "make": "Volkswagen", "model": "Tiguan", "year": 2023, "color": "Pyrite Silver", "license_plate": "VW-402", "location": "Madison, WI", "subscription": "standard", "mileage": 17600},
            {"vin": "WVWMA7AN5NW123473", "make": "Volkswagen", "model": "Passat", "year": 2023, "color": "Reflex Silver", "license_plate": "VW-403", "location": "Green Bay, WI", "subscription": "basic", "mileage": 23400},
            {"vin": "3VW2B7AJ1MM123474", "make": "Volkswagen", "model": "Jetta", "year": 2023, "color": "Deep Black Pearl", "license_plate": "VW-404", "location": "Kenosha, WI", "subscription": "premium", "mileage": 19800},
            {"vin": "1V2GR2CA3MC123475", "make": "Volkswagen", "model": "Atlas", "year": 2023, "color": "Pure White", "license_plate": "VW-405", "location": "Racine, WI", "subscription": "standard", "mileage": 14900},
            
            # Mazda fleet (5)
            {"vin": "JM3KFBDM6N0123476", "make": "Mazda", "model": "MX-30", "year": 2023, "color": "Polymetal Gray", "license_plate": "MZD-501", "location": "Indianapolis, IN", "subscription": "premium", "mileage": 9400},
            {"vin": "JM3KFBDL4N0123477", "make": "Mazda", "model": "CX-5", "year": 2023, "color": "Soul Red Crystal", "license_plate": "MZD-502", "location": "Fort Wayne, IN", "subscription": "standard", "mileage": 16200},
            {"vin": "JM3TCBCY0N0123478", "make": "Mazda", "model": "CX-9", "year": 2023, "color": "Machine Gray", "license_plate": "MZD-503", "location": "Evansville, IN", "subscription": "basic", "mileage": 21700},
            {"vin": "JM1BPBCL6N1123479", "make": "Mazda", "model": "Mazda3", "year": 2023, "color": "Snowflake White", "license_plate": "MZD-504", "location": "South Bend, IN", "subscription": "premium", "mileage": 12800},
            {"vin": "JM3KFBCM2N0123480", "make": "Mazda", "model": "CX-50", "year": 2024, "color": "Zircon Sand", "license_plate": "MZD-505", "location": "Carmel, IN", "subscription": "none", "mileage": 7600},
            
            # Subaru fleet (5)
            {"vin": "4S4WMAFD1N3123481", "make": "Subaru", "model": "Solterra", "year": 2024, "color": "Cosmic Blue Pearl", "license_plate": "SBR-601", "location": "Portland, OR", "subscription": "premium", "mileage": 6300},
            {"vin": "4S4BTANC5N3123482", "make": "Subaru", "model": "Outback", "year": 2023, "color": "Autumn Green", "license_plate": "SBR-602", "location": "Eugene, OR", "subscription": "standard", "mileage": 18300},
            {"vin": "JF2SKAGC3NH123483", "make": "Subaru", "model": "Forester", "year": 2023, "color": "Cascade Green", "license_plate": "SBR-603", "location": "Salem, OR", "subscription": "basic", "mileage": 22600},
            {"vin": "JF2GTANC5N8123484", "make": "Subaru", "model": "Crosstrek", "year": 2023, "color": "Plasma Yellow", "license_plate": "SBR-604", "location": "Bend, OR", "subscription": "premium", "mileage": 14700},
            {"vin": "JF1ZNAA19N9123485", "make": "Subaru", "model": "WRX", "year": 2023, "color": "Sapphire Blue", "license_plate": "SBR-605", "location": "Corvallis, OR", "subscription": "standard", "mileage": 11200},
            
            # Lexus fleet (5)
            {"vin": "JTHHWBHH1NA123486", "make": "Lexus", "model": "RZ 450e", "year": 2024, "color": "Ether", "license_plate": "LEX-701", "location": "Bellevue, WA", "subscription": "premium", "mileage": 4800},
            {"vin": "2T2HZMAA5NC123487", "make": "Lexus", "model": "RX 350", "year": 2023, "color": "Caviar", "license_plate": "LEX-702", "location": "Spokane, WA", "subscription": "premium", "mileage": 15400},
            {"vin": "JTHKD5BH1N2123488", "make": "Lexus", "model": "ES 300h", "year": 2023, "color": "Moonbeam Beige", "license_plate": "LEX-703", "location": "Tacoma, WA", "subscription": "standard", "mileage": 19700},
            {"vin": "JTJHARBZ0N2123489", "make": "Lexus", "model": "NX 350", "year": 2023, "color": "Grecian Water", "license_plate": "LEX-704", "location": "Vancouver, WA", "subscription": "premium", "mileage": 13200},
            {"vin": "JTHG5AFXXN5123490", "make": "Lexus", "model": "GX 460", "year": 2023, "color": "Nori Green Pearl", "license_plate": "LEX-705", "location": "Olympia, WA", "subscription": "basic", "mileage": 20800},
            
            # Acura fleet (5)
            {"vin": "19UUB6F59PA123491", "make": "Acura", "model": "ZDX", "year": 2024, "color": "Phantom Violet Pearl", "license_plate": "ACR-801", "location": "Minneapolis, MN", "subscription": "premium", "mileage": 5200},
            {"vin": "19UUB6F57PA123492", "make": "Acura", "model": "MDX", "year": 2023, "color": "Apex Blue Pearl", "license_plate": "ACR-802", "location": "St. Paul, MN", "subscription": "standard", "mileage": 16900},
            {"vin": "19UUB3F78PA123493", "make": "Acura", "model": "RDX", "year": 2023, "color": "Liquid Carbon", "license_plate": "ACR-803", "location": "Rochester, MN", "subscription": "basic", "mileage": 21300},
            {"vin": "19UUB2F37PA123494", "make": "Acura", "model": "TLX", "year": 2023, "color": "Tiger Eye Pearl", "license_plate": "ACR-804", "location": "Duluth, MN", "subscription": "premium", "mileage": 14100},
            {"vin": "19UDE2F71PA123495", "make": "Acura", "model": "Integra", "year": 2023, "color": "Indy Yellow Pearl", "license_plate": "ACR-805", "location": "Bloomington, MN", "subscription": "none", "mileage": 10600},
            
            # Rivian fleet (5)
            {"vin": "7FCTGAAA0PN123496", "make": "Rivian", "model": "R1T", "year": 2024, "color": "Launch Green", "license_plate": "RIV-901", "location": "Boulder, CO", "subscription": "premium", "mileage": 3900},
            {"vin": "7FCUDAAA8PN123497", "make": "Rivian", "model": "R1S", "year": 2024, "color": "Rivian Blue", "license_plate": "RIV-902", "location": "Denver, CO", "subscription": "premium", "mileage": 4200},
            {"vin": "7FCTGAAA9PN123498", "make": "Rivian", "model": "R1T", "year": 2023, "color": "Limestone", "license_plate": "RIV-903", "location": "Colorado Springs, CO", "subscription": "standard", "mileage": 11800},
            {"vin": "7FCUDAAA1PN123499", "make": "Rivian", "model": "R1S", "year": 2023, "color": "Glacier White", "license_plate": "RIV-904", "location": "Fort Collins, CO", "subscription": "premium", "mileage": 9300},
            {"vin": "7FCTGAAA2PN123500", "make": "Rivian", "model": "R1T", "year": 2024, "color": "El Cap Granite", "license_plate": "RIV-905", "location": "Aurora, CO", "subscription": "basic", "mileage": 6700},
            
            # Lucid fleet (5)
            {"vin": "5UXFA1C53M0123501", "make": "Lucid", "model": "Air Pure", "year": 2024, "color": "Stellar White", "license_plate": "LUC-101", "location": "Scottsdale, AZ", "subscription": "premium", "mileage": 3200},
            {"vin": "5UXFA1C54M0123502", "make": "Lucid", "model": "Air Touring", "year": 2024, "color": "Infinite Black", "license_plate": "LUC-102", "location": "Tucson, AZ", "subscription": "premium", "mileage": 4100},
            {"vin": "5UXFA1C55M0123503", "make": "Lucid", "model": "Air Grand Touring", "year": 2023, "color": "Cosmos Silver", "license_plate": "LUC-103", "location": "Mesa, AZ", "subscription": "premium", "mileage": 8900},
            {"vin": "5UXFA1C56M0123504", "make": "Lucid", "model": "Air Sapphire", "year": 2024, "color": "Zenith Red", "license_plate": "LUC-104", "location": "Chandler, AZ", "subscription": "premium", "mileage": 2800},
            {"vin": "5UXFA1C57M0123505", "make": "Lucid", "model": "Air Pure", "year": 2023, "color": "Quantum Grey", "license_plate": "LUC-105", "location": "Gilbert, AZ", "subscription": "standard", "mileage": 10300},
        ]
        
        print(f"Starting to seed 50 more cars...")
        
        created_count = 0
        skipped_count = 0
        
        for car_info in cars_data:
            # Check if car already exists
            existing = db.query(Car).filter(Car.vin == car_info["vin"]).first()
            if existing:
                print(f"Car {car_info['vin']} already exists, skipping...")
                skipped_count += 1
                continue
            
            # Randomly assign to an owner
            owner = random.choice(owners)
            
            # Determine active and connected status based on subscription
            is_active = random.choice([True, True, True, False])  # 75% active
            is_connected = random.choice([True, True, False])  # 66% connected
            
            # Build configuration JSON
            subscriptions_list = []
            if car_info["subscription"] == "premium":
                subscriptions_list = ["Premium Plan", "Remote Monitoring", "Emergency Services", "Premium Audio Analytics"]
            elif car_info["subscription"] == "standard":
                subscriptions_list = ["Standard Plan", "Basic Monitoring", "Audio Analytics"]
            elif car_info["subscription"] == "basic":
                subscriptions_list = ["Basic Plan", "Alert Notifications"]
            
            configuration = {
                "subscriptions": subscriptions_list,
                "service_settings": {
                    "audio_quality": "high" if car_info["subscription"] == "premium" else "medium",
                    "retention_days": 90 if car_info["subscription"] == "premium" else 30,
                    "real_time_alerts": car_info["subscription"] in ["premium", "standard"]
                },
                "location": car_info["location"],
                "mileage": car_info["mileage"]
            }
            
            new_car = Car(
                vin=car_info["vin"],
                make=car_info["make"],
                model=car_info["model"],
                year=car_info["year"],
                color=car_info["color"],
                license_plate=car_info["license_plate"],
                owner_id=owner.id,
                is_active=is_active,
                is_connected=is_connected,
                configuration=configuration
            )
            
            db.add(new_car)
            created_count += 1
        
        db.commit()
        print(f"\n✅ Successfully created {created_count} new cars!")
        print(f"⏭️  Skipped {skipped_count} existing cars")
        print(f"📊 Total cars in database: {created_count + skipped_count + 22}")
        
    except Exception as e:
        print(f"Error seeding cars: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_50_more_cars()
