import pandas as pd
import random
import customtkinter as ctk
import os
import sys

# Set the appearance
ctk.set_appearance_mode("dark")

class CameraApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. WINDOW SETUP
        self.title("Camera Setup Randomizer")
        self.geometry("500x750")
        self.configure(fg_color="#1a1a1a") # Charcoal Background
        self.draw_count = 0

        # --- SMART PATH LOGIC ---
        if getattr(sys, 'frozen', False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))

        self.file_path = os.path.join(application_path, 'gear_list.xlsx')
        
        # --- UI LAYOUT ---
        self.title_label = ctk.CTkLabel(self, text="📸 GEAR RANDOMIZER", font=("Arial", 24, "bold"), text_color="white")
        self.title_label.pack(pady=20)

        self.history_box = ctk.CTkTextbox(
            self, 
            width=450, 
            height=500, 
            font=("Consolas", 14),
            fg_color="#2b2b2b",
            text_color="#e0e0e0",
            border_color="#444444", 
            border_width=2
        )
        self.history_box.pack(pady=10)
        self.history_box.insert("0.0", "Draw a setup...\n" + "-"*40 + "\n")

        self.draw_button = ctk.CTkButton(
            self, 
            text="GAMBLE", 
            command=self.draw_setup, 
            height=60, 
            font=("Arial", 18, "bold"),
            fg_color="#cc0000",
            hover_color="#aa0000",
            text_color="white"
        )
        self.draw_button.pack(pady=20)

        # --- LOAD DATA ---
        try:
            self.bodies_df = pd.read_excel(self.file_path, sheet_name='Bodies')
            self.lenses_df = pd.read_excel(self.file_path, sheet_name='Lenses')
            self.acc_df = pd.read_excel(self.file_path, sheet_name='Accessories')
        except Exception as e:
            self.history_box.insert("0.0", f"CRITICAL ERROR: Could not find '{self.file_path}'\n")

    def draw_setup(self):
        self.draw_count += 1
        
        # 1. LOGIC: Pick Body
        body = self.bodies_df.sample().iloc[0]
        body_name = str(body['Body']).strip()
        mounts = [m.strip().lower() for m in str(body['Mount']).split(',')]

        # 2. LOGIC: Pick Lens
        comp_lenses = self.lenses_df[self.lenses_df['Mount'].str.lower().isin(mounts)]
        lens_name = comp_lenses.sample().iloc[0]['Lens'] if not comp_lenses.empty else "No Lens Found"

        # 3. LOGIC: Pick Accessories (Updated with "Screen")
        selected_acc = []
        active_conflicts = set()
        
        # ADDED "Screen" TO THIS LIST BELOW:
        category_order = ['Drive', 'Finder', 'Screen', 'Flash', 'Misc', 'Strap', 'None']
        
        def is_comp(row):
            spec = str(row.get('SpecificBodyRequirement', '')).lower()
            if spec not in ['nan', '', 'none']:
                return body_name.lower() in [r.strip() for r in spec.split(',')]
            acc_m = str(row.get('CompatibleMount', 'All')).lower()
            if acc_m in ['all', 'any', 'nan', '']: return True
            return any(m in [am.strip() for am in acc_m.split(',')] for m in mounts)

        potential = self.acc_df[self.acc_df.apply(is_comp, axis=1)]

        for cat in category_order:
            cat_pool = potential[potential['IncompatibilityGroup'].astype(str).str.lower() == cat.lower()]
            if cat == 'None' and cat_pool.empty:
                cat_pool = potential[potential['IncompatibilityGroup'].isna()]
            
            if not cat_pool.empty:
                for _, row in cat_pool.sample(frac=1).iterrows():
                    name = row['Accessory']
                    group = str(row.get('IncompatibilityGroup', 'None'))
                    req = str(row.get('RequiresAccessory', 'None'))
                    
                    if group in active_conflicts: continue
                    if req.lower() not in ['none', 'nan', ''] and req not in selected_acc: continue

                    if random.choice([True, False]):
                        selected_acc.append(name)
                        if group != 'None': active_conflicts.add(group)
                        break

        # --- 4. DISPLAY RESULT & HISTORY LIMIT ---
        result = (f"DRAW #{self.draw_count}\n"
                  f"BODY:  {body_name}\n"
                  f"LENS:  {lens_name}\n"
                  f"GEAR:  {', '.join(selected_acc) if selected_acc else 'None'}\n"
                  f"{'-'*40}\n")
        
        self.history_box.insert("0.0", result)

        content = self.history_box.get("0.0", "end").strip()
        draws = content.split("-" * 40)
        if len(draws) > 11:
            self.history_box.delete("0.0", "end")
            new_content = ("-" * 40).join(draws[:10]) + "\n" + "-" * 40
            self.history_box.insert("0.0", new_content)

if __name__ == "__main__":
    app = CameraApp()
    app.mainloop()