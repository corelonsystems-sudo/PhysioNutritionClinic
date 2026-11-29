from django import forms
from .models import Member, VitalSigns, Triage, Assessment, TriageAssessment
# Legacy compatibility alias
Patient = Member

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'first_name', 'middle_name', 'last_name', 'date_of_birth', 'gender', 'marital_status',
            'national_id', 'phone', 'alternate_phone', 'email',
            'address_line1', 'address_line2', 'city', 'district', 'village', 'postal_code', 'country',
            'next_of_kin_name', 'next_of_kin_phone', 'next_of_kin_relationship', 'next_of_kin_address',
            'occupation', 'employer', 'monthly_income',
            'member_type', 'registration_fee_paid'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-control'}),
            'address_line2': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'marital_status': forms.Select(attrs={'class': 'form-control'}),
            'national_id': forms.TextInput(attrs={'class': 'form-control'}),
            'alternate_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'district': forms.TextInput(attrs={'class': 'form-control'}),
            'village': forms.TextInput(attrs={'class': 'form-control'}),
            'next_of_kin_name': forms.TextInput(attrs={'class': 'form-control'}),
            'next_of_kin_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'next_of_kin_relationship': forms.TextInput(attrs={'class': 'form-control'}),
            'next_of_kin_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'occupation': forms.TextInput(attrs={'class': 'form-control'}),
            'employer': forms.TextInput(attrs={'class': 'form-control'}),
            'monthly_income': forms.NumberInput(attrs={'class': 'form-control', 'step': '1000'}),
            'member_type': forms.Select(attrs={'class': 'form-control'}),
            'registration_fee_paid': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class VisitingPatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'first_name', 'last_name', 'gender', 'date_of_birth', 'phone', 'email',
            'member_type'
        ]
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+256XXXXXXXXX'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'member_type': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields optional for visiting patients
        for field in self.fields:
            self.fields[field].required = False

class VitalSignsForm(forms.ModelForm):
    class Meta:
        model = VitalSigns
        fields = [
            'height', 'weight', 'blood_pressure_systolic', 'blood_pressure_diastolic',
            'heart_rate', 'temperature', 'respiratory_rate', 'oxygen_saturation', 'notes'
        ]
        widgets = {
            'height': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'cm'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': 'kg'}),
            'blood_pressure_systolic': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mmHg'}),
            'blood_pressure_diastolic': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mmHg'}),
            'heart_rate': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'BPM'}),
            'temperature': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'placeholder': '°C'}),
            'respiratory_rate': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'breaths/min'}),
            'oxygen_saturation': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '%'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class TriageForm(forms.ModelForm):
    class Meta:
        model = Triage
        fields = [
            'chief_complaint', 'pain_scale', 'priority_level', 'assigned_department', 'symptoms',
            'onset', 'duration', 'notes'
        ]
        widgets = {
            'chief_complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'pain_scale': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 10}),
            'priority_level': forms.Select(attrs={'class': 'form-control'}),
            'assigned_department': forms.Select(attrs={'class': 'form-control'}),
            'symptoms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'onset': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 2 hours ago'}),
            'duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., ongoing for 3 days'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

class PhysiotherapyAssessmentForm(forms.ModelForm):
    # Additional physiotherapy-specific fields
    affected_body_parts = forms.CharField(
        widget=forms.HiddenInput(attrs={'id': 'affected_body_parts'}),
        required=False,
        help_text="Body parts selected on diagram"
    )
    pain_location = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Describe pain location and characteristics'}),
        required=False
    )
    range_of_motion = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Document range of motion limitations'}),
        required=False
    )
    muscle_strength = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Assess muscle strength (0-5 scale)'}),
        required=False
    )
    functional_assessment = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Activities of daily living, mobility, balance'}),
        required=False
    )
    posture_analysis = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Postural abnormalities and alignment'}),
        required=False
    )
    special_tests = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Orthopedic tests performed and results'}),
        required=False
    )
    
    class Meta:
        model = Assessment
        fields = [
            'assessment_type', 'related_triage', 'chief_complaint', 
            'history_of_present_illness', 'affected_body_parts', 'pain_location',
            'physical_examination', 'range_of_motion', 'muscle_strength', 
            'functional_assessment', 'posture_analysis', 'special_tests',
            'mobility_status', 'diagnosis', 'treatment_plan', 
            'follow_up_required', 'follow_up_date', 'follow_up_instructions', 'notes'
        ]
        widgets = {
            'assessment_type': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'related_triage': forms.Select(attrs={'class': 'form-control'}),
            'chief_complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'required': True}),
            'history_of_present_illness': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'physical_examination': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'mobility_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ambulatory, wheelchair, assistive devices'}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'treatment_plan': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'follow_up_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'follow_up_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'follow_up_instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure required fields are marked as required
        self.fields['assessment_type'].required = True
        self.fields['chief_complaint'].required = True
        
        # Make related_triage optional (legacy field)
        self.fields['related_triage'].required = False
        
        # Add help text for required fields
        self.fields['assessment_type'].help_text = "Required: Select the type of assessment"
        self.fields['chief_complaint'].help_text = "Required: Primary reason for this visit"

class NutritionAssessmentForm(forms.ModelForm):
    # Additional nutrition-specific fields
    dietary_history = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Current eating patterns, food preferences, restrictions'}),
        required=False
    )
    anthropometric_measurements = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Height, weight, BMI, body composition, waist circumference'}),
        required=False
    )
    biochemical_data = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Lab values, blood glucose, lipids, vitamins, minerals'}),
        required=False
    )
    clinical_signs = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Physical signs of nutritional deficiency or excess'}),
        required=False
    )
    food_allergies_intolerances = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Known food allergies, intolerances, sensitivities'}),
        required=False
    )
    nutritional_goals = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Weight management, disease management, performance goals'}),
        required=False
    )
    meal_planning = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Meal plan recommendations, portion sizes, timing'}),
        required=False
    )
    
    class Meta:
        model = Assessment
        fields = [
            'assessment_type', 'related_triage', 'chief_complaint', 
            'dietary_history', 'anthropometric_measurements',
            'clinical_signs', 'food_allergies_intolerances',
            'physical_examination', 'nutritional_goals', 'diagnosis',
            'treatment_plan', 'follow_up_required', 'follow_up_date', 
            'follow_up_instructions', 'notes'
        ]
        widgets = {
            'assessment_type': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'related_triage': forms.Select(attrs={'class': 'form-control'}),
            'chief_complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'required': True}),
            'physical_examination': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'treatment_plan': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'follow_up_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'follow_up_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'follow_up_instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure required fields are marked as required
        self.fields['assessment_type'].required = True
        self.fields['chief_complaint'].required = True
        
        # Make related_triage optional (legacy field)
        self.fields['related_triage'].required = False
        
        # Mark optional fields as not required
        self.fields['diagnosis'].required = False
        self.fields['treatment_plan'].required = False
        self.fields['follow_up_required'].required = False
        self.fields['follow_up_date'].required = False
        self.fields['follow_up_instructions'].required = False
        
        # Add help text for required fields
        self.fields['assessment_type'].help_text = "Required: Select the type of assessment"
        self.fields['chief_complaint'].help_text = "Required: Primary reason for this visit"

# General assessment form for other departments
class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = [
            'assessment_type', 'department', 'related_triage', 'chief_complaint', 
            'history_of_present_illness', 'physical_examination', 'mobility_status', 
            'mental_status', 'diagnosis', 'treatment_plan', 'follow_up_required', 
            'follow_up_date', 'follow_up_instructions', 'notes'
        ]
        widgets = {
            'assessment_type': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'department': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'related_triage': forms.Select(attrs={'class': 'form-control'}),
            'chief_complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'required': True}),
            'history_of_present_illness': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'physical_examination': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'mobility_status': forms.TextInput(attrs={'class': 'form-control'}),
            'mental_status': forms.TextInput(attrs={'class': 'form-control'}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'treatment_plan': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'follow_up_required': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'follow_up_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'follow_up_instructions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure required fields are marked as required
        self.fields['assessment_type'].required = True
        self.fields['chief_complaint'].required = True
        
        # Make related_triage optional (legacy field)
        self.fields['related_triage'].required = False
        
        # Add help text for required fields
        self.fields['assessment_type'].help_text = "Required: Select the type of assessment"
        self.fields['chief_complaint'].help_text = "Required: Primary reason for this visit"

# Legacy form - keep for backward compatibility
class TriageAssessmentForm(forms.ModelForm):
    class Meta:
        model = TriageAssessment
        fields = [
            'chief_complaint', 'pain_scale', 'priority_level', 'assigned_department', 'symptoms',
            'onset', 'duration', 'mobility_status', 'mental_status', 'notes'
        ]
        widgets = {
            'chief_complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'pain_scale': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 10}),
            'priority_level': forms.Select(attrs={'class': 'form-control'}),
            'assigned_department': forms.Select(attrs={'class': 'form-control'}),
            'symptoms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'onset': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 2 hours ago'}),
            'duration': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., ongoing for 3 days'}),
            'mobility_status': forms.TextInput(attrs={'class': 'form-control'}),
            'mental_status': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
