#include <iostream>
#include <string>
#include <cmath>

#include <FL/Fl.H>
#include <FL/Fl_Window.H>
#include <FL/Fl_Button.H>
#include <FL/Fl_Input.H>
#include <FL/Fl_Output.H>
#include <FL/Fl_Box.H>
#include <FL/Fl_Scroll.H>
#include <FL/fl_draw.H>

using namespace std;


// Widgeturi cu valorile pentru fond si sursa la t0 si t1:
Fl_Box *fond_t0[10];      // 10 boxuri pt. 10 masurari de fond la timpul t0 (nemodificabile de user)
Fl_Box *sursa_t0[10];     // 10 masurari ale sursei de Cs137 la t0 (nemodificabile)
Fl_Input *fond_t1[10];    // 10 masurari fond la timpul curent (user-input)
Fl_Input *sursa_t1[10];   // 10 masurari aceeasi sursa etalon de Cs137 la t0 (user-input)

Fl_Box *fond_t0_text;     // boxul contine textul "Fondul la t0:"
Fl_Box *sursa_t0_text;    // boxul contine textul "Sursa la t0:"
Fl_Box *fond_t1_text;     // boxul contine textul "Fondul la t1:"
Fl_Box *sursa_t1_text;    // boxul contine textul "Sursa la t1:"

// Widgeturi calcule fond la t0:
Fl_Output *medie_fond_t0, *s_individual_fond_t0, *s_mediu_fond_t0, *s_mediu_procentual_fond_t0, *rata_fond_t0;
Fl_Box *medie_fond_t0_text, *s_individual_fond_t0_text, *s_mediu_fond_t0_text, *s_mediu_procentual_fond_t0_text, *rata_fond_t0_text, *timp_fond_t0_text;

// Widgeturi calcule sursa la t0:
Fl_Output *medie_sursa_t0, *s_individual_sursa_t0, *s_mediu_sursa_t0, *s_mediu_procentual_sursa_t0, *rata_sursa_t0, *u_fond_t0;
Fl_Box *medie_sursa_t0_text, *s_individual_sursa_t0_text, *s_mediu_sursa_t0_text, *s_mediu_procentual_sursa_t0_text, *rata_sursa_t0_text, *u_fond_t0_text, *timp_sursa_t0_text;

// Widgeturi calcule fond la t1:
Fl_Output *medie_fond_t1, *s_individual_fond_t1, *s_mediu_fond_t1, *s_mediu_procentual_fond_t1, *rata_fond_t1;
Fl_Input *timp_fond_t1;
Fl_Box *medie_fond_t1_text, *s_individual_fond_t1_text, *s_mediu_fond_t1_text, *s_mediu_procentual_fond_t1_text, *rata_fond_t1_text, *timp_fond_t1_text;

// Widgeturi calcule sursa la t1:
Fl_Output *medie_sursa_t1, *s_individual_sursa_t1, *s_mediu_sursa_t1, *s_mediu_procentual_sursa_t1, *rata_sursa_t1, *u_fond_t1;
Fl_Input *timp_sursa_t1;
Fl_Box *medie_sursa_t1_text, *s_individual_sursa_t1_text, *s_mediu_sursa_t1_text, *s_mediu_procentual_sursa_t1_text, *rata_sursa_t1_text, *u_fond_t1_text, *timp_sursa_t1_text;

// Header-ul documentului:
Fl_Box *data_masurare_text;  // se trece in box "Data de masurare: ..." se completeaza cu data t1
Fl_Input *data_masurare;     // stringul care se trece de user cu data la care s-a facut masurarea (se lasa string, nu se converteste in double)
Fl_Box *sursa_info;          // se trece in box "Sursa etalon 137Cs SEG 7-508, punctiforma"
Fl_Box *activitate_t0_text;  // se trece in box "Activitatea la T0(23.10.2025): 3220 +/- 96 (k=2) [Bq]"

// Widgeturi cu activitatea care se trece in NaI.csv:
Fl_Box *activitate_t1_text, *inc_activitate_t1_text;
Fl_Output *activitate_t1_nr, *inc_activitate_t1_nr;   // se completeaza la apasarea butonului de calculare

// Mesaj de warning daca nu sunt completate toate campurile cu date
Fl_Box *warning_msg;


// MEDIA ARITMETICA
double avg(double nums[10]) {
    double sum = 0;

    for(int i=0; i<10; i++) {
        sum += nums[i];
    }

    sum = sum / 10.0;
    return sum;
}

// ABATEREA STANDARD INDIVIDUALA sn-1
double stdev(double nums[10]) {
    double average = avg(nums);
    double s = 0;

    for(int i=0; i<10; i++) {
        s += (nums[i] - average) * (nums[i] - average);
    }

    s = sqrt(s / 9.0);
    return s;
}

// FUNCTIA CARE CALCULEAZA ACTIVITATEA LA T1
void calculate(Fl_Widget*, void*) {

    int aux_warning = 0;

    string data_masuratorii = data_masurare->value();
    if(!data_masuratorii.empty()) {
        // cout << "\n\nDATA LA CARE S-A FACUT MASURAREA: " << data_masuratorii << "\n\n";
        aux_warning++;
    }

    // CALCULE FOND SI SURSA LA T0:
    double f0[10] = {4705.0, 4550.0, 4574.0, 4499.0, 4391.0, 4442.0, 4582.0, 4571.0, 4565.0, 4620.0};  // fondul la t0
    double m0[10] = {9386.0, 9542.0, 9498.0, 9379.0, 9316.0, 9539.0, 9404.0, 9413.0, 9345.0, 9380.0};  // sursa la t0
    int t_f0 = 300;  // 300 secunde fondul la t0
    int t_m0 = 60;   // 60 secunde sursa la t0
    // Calcule fond la t0
    double f_med0 = avg(f0);                 // medie fond la t0
    double f_snindiv0 = stdev(f0);           // abaterea standard individuala sn-1 pt. fond
    double f_snmed0 = stdev(f0) / sqrt(10);  // abaterea medie sn pt. fond
    double f_r0 = f_med0 / t_f0;             // rata fond (val. medie fond / timp fond)
    double f_snproc0 = f_snmed0 / f_med0;    // abaterea medie procentuala pt. fond
    // Calcule sursa la t0
    double m_med0 = avg(m0);                 // medie sursa la t0
    double m_snindiv0 = stdev(m0);           // abaterea standard individuala sn-1 pt. sursa
    double m_snmed0 = stdev(m0) / sqrt(10);  // abaterea medie sn pt. sursa
    double m_r0 = m_med0 / t_m0;             // rata sursa (val. medie sursa / timp sursa)
    double m_snproc0 = m_snmed0 / m_med0;    // abaterea medie procentuala pt. sursa
    double m_ufond0 = (f_r0 / (m_r0 - f_r0)) * f_snproc0;  // u_fond la t0

    // CALCULE FOND SI SURSA LA T1:
    double f1[10], m1[10];   // fondul la t1 si sursa la t1
    for(int i=0; i<10; i++) {
        string aux_f1 = fond_t1[i]->value();
        string aux_m1 = sursa_t1[i]->value();
        if(!aux_f1.empty()) {
            f1[i] = stod(fond_t1[i]->value()); aux_warning++;
        }
        if(!aux_m1.empty()) {
            m1[i] = stod(sursa_t1[i]->value()); aux_warning++;
        }
    }
    string aux_t_f1 = timp_fond_t1->value();
    string aux_t_m1 = timp_sursa_t1->value();
    int t_f1, t_m1;
    if(!aux_t_f1.empty()) {
        t_f1 = stoi(timp_fond_t1->value()); aux_warning++;
    }
    if(!aux_t_m1.empty()) {
        t_m1 = stoi(timp_sursa_t1->value()); aux_warning++;
    }

    // Daca toate cele 23 campuri de Inputuri sunt completate atunci se fac calculele si se afiseaza activitatea finala
    if(aux_warning == 23)
    {
        // Calcule fond la t1
        double f_med1 = avg(f1);
        double f_snindiv1 = stdev(f1);
        double f_snmed1 = stdev(f1) / sqrt(10);
        double f_r1 = f_med1 / t_f1;
        double f_snproc1 = f_snmed1 / f_med1;
        // Calcule sursa la t1
        double m_med1 = avg(m1);
        double m_snindiv1 = stdev(m1);
        double m_snmed1 = stdev(m1) / sqrt(10);
        double m_r1 = m_med1 / t_m1;
        double m_snproc1 = m_snmed1 / m_med1;
        double m_ufond1 = (f_r1 / (m_r1 - f_r1)) * f_snproc1;

        // CALCUL ACTIVITATEA CARE SE TRECE IN NaI.csv:
        double activitate0 = 3220.21;     // activitatea la t0 (cele 2 valori se trec in Boxul din Header)
        double inc_activitate0 = 96.06;   // inc. la t0 pt. k=2
        double activitate1 = ( (m_r1/(1-0.00001*m_r1)-f_r1)*activitate0 ) / ( m_r0/(1-0.00001*m_r0)-f_r0 );
        double inc_activitate1 = activitate1 * 2 * sqrt( pow((inc_activitate0/activitate0)/2,2) + pow(m_snproc1,2) + pow(m_ufond1,2) + pow(m_snproc0,2) + pow(m_ufond0,2) );

        // Completare Fl_Output's:
        medie_fond_t0->value(to_string(f_med0).c_str());
        s_individual_fond_t0->value(to_string(f_snindiv0).c_str());
        s_mediu_fond_t0->value(to_string(f_snmed0).c_str());
        s_mediu_procentual_fond_t0->value(to_string(f_snproc0).c_str());
        rata_fond_t0->value(to_string(f_r0).c_str());

        medie_sursa_t0->value(to_string(m_med0).c_str());
        s_individual_sursa_t0->value(to_string(m_snindiv0).c_str());
        s_mediu_sursa_t0->value(to_string(m_snmed0).c_str());
        s_mediu_procentual_sursa_t0->value(to_string(m_snproc0).c_str());
        rata_sursa_t0->value(to_string(m_r0).c_str());
        u_fond_t0->value(to_string(m_ufond0).c_str());

        medie_fond_t1->value(to_string(f_med1).c_str());
        s_individual_fond_t1->value(to_string(f_snindiv1).c_str());
        s_mediu_fond_t1->value(to_string(f_snmed1).c_str());
        s_mediu_procentual_fond_t1->value(to_string(f_snproc1).c_str());
        rata_fond_t1->value(to_string(f_r1).c_str());

        medie_sursa_t1->value(to_string(m_med1).c_str());
        s_individual_sursa_t1->value(to_string(m_snindiv1).c_str());
        s_mediu_sursa_t1->value(to_string(m_snmed1).c_str());
        s_mediu_procentual_sursa_t1->value(to_string(m_snproc1).c_str());
        rata_sursa_t1->value(to_string(m_r1).c_str());
        u_fond_t1->value(to_string(m_ufond1).c_str());

        activitate_t1_nr->value(to_string(activitate1).c_str());
        inc_activitate_t1_nr->value(to_string(inc_activitate1).c_str());

        warning_msg->label("");
    }
    else warning_msg->label("COMPLETATI TOATE CAMPURILE !!");
}


double aux_f0[10] = {4705.0, 4550.0, 4574.0, 4499.0, 4391.0, 4442.0, 4582.0, 4571.0, 4565.0, 4620.0};  // de folosit pt. a trece valorile in boxurile cu fond si sursa la t0
double aux_m0[10] = {9386.0, 9542.0, 9498.0, 9379.0, 9316.0, 9539.0, 9404.0, 9413.0, 9345.0, 9380.0};

int main()
{
const char* text;    // variabila in care scriu textele din boxuri
int dx = 0, dy = 0;  // pt. calculat lungimea si latimea textului dintr-un Box


Fl_Window win(1200, 700, "Stabilitate NaI-LMRI");
Fl_Scroll scroll(0, 0, 1200, 700);
scroll.type(Fl_Scroll::VERTICAL);

fl_font(FL_HELVETICA, FL_NORMAL_SIZE);


// ~~~~~~~~~~~~~~~~~~~ HEADER ~~~~~~~~~~~~~~~~~~~
text = "Data masurarii stabilitatii: ";
fl_measure(text, dx, dy);   // masoara lungimea si latimea stringului din variabila text
data_masurare_text = new Fl_Box(30, 30, dx+10, 60, text);
data_masurare_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
data_masurare_text->labelcolor(FL_BLUE);
data_masurare = new Fl_Input(30+dx+10, 30, 100, 60);

text = "Sursa etalon: 137Cs SEG7-508, punctiforma";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
sursa_info = new Fl_Box(30, 100, dx+10, 60, text);
sursa_info->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
sursa_info->labelcolor(FL_BLUE);

text = "Activitatea la T0(23.10.2025): 3220 +/- 96 (k=2) [Bq]";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
activitate_t0_text = new Fl_Box(30, 170, dx+10, 60, text);
activitate_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
activitate_t0_text->labelcolor(FL_BLUE);
// ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

text = "Fondul la T0:";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
fond_t0_text = new Fl_Box(30, 260, dx+10, 60, text);
fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
fond_t0_text->box(FL_BORDER_BOX);

for(int i=0; i<10; i++) {
    string string_vals = to_string(aux_f0[i]);
    fond_t0[i] = new Fl_Box(30, 330+60*i, 100, 60);
    fond_t0[i]->copy_label(string_vals.c_str());
}

text = "Sursa la T0:";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
sursa_t0_text = new Fl_Box(600, 260, dx+10, 60, text);
sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
sursa_t0_text->box(FL_BORDER_BOX);

for(int i=0; i<10; i++) {
    string string_vals = to_string(aux_m0[i]);
    sursa_t0[i] = new Fl_Box(600, 330+60*i, 100, 60);
    sursa_t0[i]->copy_label(string_vals.c_str());
}

// 0000oooo0000oooo0000oooo0000oooo0000ooOoo0000oooo0000oooo0000oooo0000oooo0000oooo
// ==== 1. REZULTATE FOND LA T0 ====
text = "Media fond: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
medie_fond_t0_text = new Fl_Box(30, 940, dx+10, 60, text);
medie_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
medie_fond_t0 = new Fl_Output(30+dx+10, 940, 100, 60);
medie_fond_t0->box(FL_NO_BOX);

text = "Abaterea s_(n-1): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_individual_fond_t0_text = new Fl_Box(30, 1010, dx+10, 60, text);
s_individual_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_individual_fond_t0 = new Fl_Output(30+dx+10, 1010, 100, 60);
s_individual_fond_t0->box(FL_NO_BOX);

text = "Abaterea medie s_(n): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_fond_t0_text = new Fl_Box(30, 1080, dx+10, 60, text);
s_mediu_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_fond_t0 = new Fl_Output(30+dx+10, 1080, 100, 60);
s_mediu_fond_t0->box(FL_NO_BOX);

text = "Timp de masurare: 300 s";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
timp_fond_t0_text = new Fl_Box(30, 1150, dx+10, 60, text);
timp_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);

text = "Rata fond (imp./s): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
rata_fond_t0_text = new Fl_Box(30, 1220, dx+10, 60, text);
rata_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
rata_fond_t0 = new Fl_Output(30+dx+10, 1220, 100, 60);
rata_fond_t0->box(FL_NO_BOX);

text = "s_(n) procentual %: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_procentual_fond_t0_text = new Fl_Box(30, 1290, dx+10, 60, text);
s_mediu_procentual_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_procentual_fond_t0 = new Fl_Output(30+dx+10, 1290, 100, 60);
s_mediu_procentual_fond_t0->box(FL_NO_BOX);

// 0000oooo0000oooo0000oooo0000oooo0000ooOoo0000oooo0000oooo0000oooo0000oooo0000oooo
// ==== 2. REZULTATE SURSA LA T0 ====
text = "Media sursa: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
medie_sursa_t0_text = new Fl_Box(600, 940, dx+10, 60, text);
medie_sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
medie_sursa_t0 = new Fl_Output(600+dx+10, 940, 100, 60);
medie_sursa_t0->box(FL_NO_BOX);

text = "Abaterea s_(n-1): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_individual_sursa_t0_text = new Fl_Box(600, 1010, dx+10, 60, text);
s_individual_sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_individual_sursa_t0 = new Fl_Output(600+dx+10, 1010, 100, 60);
s_individual_sursa_t0->box(FL_NO_BOX);

text = "Abaterea medie s_(n): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_sursa_t0_text = new Fl_Box(600, 1080, dx+10, 60, text);
s_mediu_sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_sursa_t0 = new Fl_Output(600+dx+10, 1080, 100, 60);
s_mediu_sursa_t0->box(FL_NO_BOX);

text = "Timp de masurare: 60 s";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
timp_sursa_t0_text = new Fl_Box(600, 1150, dx+10, 60, text);
timp_sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);

text = "Rata sursa (imp./s): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
rata_sursa_t0_text = new Fl_Box(600, 1220, dx+10, 60, text);
rata_sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
rata_sursa_t0 = new Fl_Output(600+dx+10, 1220, 100, 60);
rata_sursa_t0->box(FL_NO_BOX);

text = "s_(n) procentual %: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_procentual_sursa_t0_text = new Fl_Box(600, 1290, dx+10, 60, text);
s_mediu_procentual_sursa_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_procentual_sursa_t0 = new Fl_Output(600+dx+10, 1290, 100, 60);
s_mediu_procentual_sursa_t0->box(FL_NO_BOX);

text = "u_fond procentual %: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
u_fond_t0_text = new Fl_Box(600, 1360, dx+10, 60, text);
u_fond_t0_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
u_fond_t0 = new Fl_Output(600+dx+10, 1360, 100, 60);
u_fond_t0->box(FL_NO_BOX);

// 0000oooo0000oooo0000oooo0000oooo0000ooOoo0000oooo0000oooo0000oooo0000oooo0000oooo

text = "Fondul la T1:";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
fond_t1_text = new Fl_Box(30, 1450, dx+10, 60, text);
fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
fond_t1_text->box(FL_BORDER_BOX);

for(int i=0; i<10; i++) {
    fond_t1[i] = new Fl_Input(30, 1520+60*i, 100, 60);
}

text = "Sursa la T1:";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
sursa_t1_text = new Fl_Box(600, 1450, dx+10, 60, text);
sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
sursa_t1_text->box(FL_BORDER_BOX);

for(int i=0; i<10; i++) {
    sursa_t1[i] = new Fl_Input(600, 1520+60*i, 100, 60);
}

// 0000oooo0000oooo0000oooo0000oooo0000ooOoo0000oooo0000oooo0000oooo0000oooo0000oooo
// ==== 3. REZULTATE FOND LA T1 ====
text = "Media fond: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
medie_fond_t1_text = new Fl_Box(30, 2130, dx+10, 60, text);
medie_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
medie_fond_t1 = new Fl_Output(30+dx+10, 2130, 100, 60);
medie_fond_t1->box(FL_NO_BOX);

text = "Abaterea s_(n-1): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_individual_fond_t1_text = new Fl_Box(30, 2200, dx+10, 60, text);
s_individual_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_individual_fond_t1 = new Fl_Output(30+dx+10, 2200, 100, 60);
s_individual_fond_t1->box(FL_NO_BOX);

text = "Abaterea medie s_(n): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_fond_t1_text = new Fl_Box(30, 2270, dx+10, 60, text);
s_mediu_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_fond_t1 = new Fl_Output(30+dx+10, 2270, 100, 60);
s_mediu_fond_t1->box(FL_NO_BOX);

text = "Timp de masurare (sec.): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
timp_fond_t1_text = new Fl_Box(30, 2340, dx+10, 60, text);
timp_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
timp_fond_t1 = new Fl_Input(30+dx+10, 2340, 100, 60);

text = "Rata fond (imp./s): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
rata_fond_t1_text = new Fl_Box(30, 2410, dx+10, 60, text);
rata_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
rata_fond_t1 = new Fl_Output(30+dx+10, 2410, 100, 60);
rata_fond_t1->box(FL_NO_BOX);

text = "s_(n) procentual %: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_procentual_fond_t1_text = new Fl_Box(30, 2480, dx+10, 60, text);
s_mediu_procentual_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_procentual_fond_t1 = new Fl_Output(30+dx+10, 2480, 100, 60);
s_mediu_procentual_fond_t1->box(FL_NO_BOX);

// 0000oooo0000oooo0000oooo0000oooo0000ooOoo0000oooo0000oooo0000oooo0000oooo0000oooo
// ==== 4. REZULTATE SURSA LA T1 ====
text = "Media sursa: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
medie_sursa_t1_text = new Fl_Box(600, 2130, dx+10, 60, text);
medie_sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
medie_sursa_t1 = new Fl_Output(600+dx+10, 2130, 100, 60);
medie_sursa_t1->box(FL_NO_BOX);

text = "Abaterea s_(n-1): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_individual_sursa_t1_text = new Fl_Box(600, 2200, dx+10, 60, text);
s_individual_sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_individual_sursa_t1 = new Fl_Output(600+dx+10, 2200, 100, 60);
s_individual_sursa_t1->box(FL_NO_BOX);

text = "Abaterea medie s_(n): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_sursa_t1_text = new Fl_Box(600, 2270, dx+10, 60, text);
s_mediu_sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_sursa_t1 = new Fl_Output(600+dx+10, 2270, 100, 60);
s_mediu_sursa_t1->box(FL_NO_BOX);

text = "Timp de masurare (sec.): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
timp_sursa_t1_text = new Fl_Box(600, 2340, dx+10, 60, text);
timp_sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
timp_sursa_t1 = new Fl_Input(600+dx+10, 2340, 100, 60);

text = "Rata sursa (imp./s): ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
rata_sursa_t1_text = new Fl_Box(600, 2410, dx+10, 60, text);
rata_sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
rata_sursa_t1 = new Fl_Output(600+dx+10, 2410, 100, 60);
rata_sursa_t1->box(FL_NO_BOX);

text = "s_(n) procentual %: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
s_mediu_procentual_sursa_t1_text = new Fl_Box(600, 2480, dx+10, 60, text);
s_mediu_procentual_sursa_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
s_mediu_procentual_sursa_t1 = new Fl_Output(600+dx+10, 2480, 100, 60);
s_mediu_procentual_sursa_t1->box(FL_NO_BOX);

text = "u_fond procentual %: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
u_fond_t1_text = new Fl_Box(600, 2550, dx+10, 60, text);
u_fond_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
u_fond_t1 = new Fl_Output(600+dx+10, 2550, 100, 60);
u_fond_t1->box(FL_NO_BOX);

// 0000oooo0000oooo0000oooo0000oooo0000ooOoo0000oooo0000oooo0000oooo0000oooo0000oooo
text = "Activitatea care se trece in NaI.csv: ";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
activitate_t1_text = new Fl_Box(30, 2650, dx+10, 60, text);
activitate_t1_text->align(FL_ALIGN_LEFT | FL_ALIGN_INSIDE);
activitate_t1_nr = new Fl_Output(30+dx+10, 2650, 100, 60);
activitate_t1_nr->color(FL_YELLOW);
Fl_Box *plus_minus = new Fl_Box(130+dx+10, 2650, 50, 60, "+/-");
inc_activitate_t1_nr = new Fl_Output(180+dx+10, 2650, 100, 60);
inc_activitate_t1_nr->color(FL_YELLOW);
int aux_dx = dx;
text = " (k=2) [Bq]";
dx = 0; dy = 0;
fl_measure(text, dx, dy);
inc_activitate_t1_text = new Fl_Box(280+aux_dx+10, 2650, dx+10, 60, text);

Fl_Button *button = new Fl_Button(50, 2750, 120, 60, "CALCULEAZA");
button->callback(calculate);

warning_msg = new Fl_Box(30, 2830, 300, 60);
warning_msg->labelcolor(FL_RED);

scroll.end();
win.end();
win.show();

return Fl::run();
}
