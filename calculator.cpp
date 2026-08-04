#include <iostream>
#include <string>
#include <FL/Fl.H>
#include <FL/Fl_Window.H>
#include <FL/Fl_Button.H>
#include <FL/Fl_Input.H>
#include <FL/Fl_Output.H>
#include <FL/Fl_Box.H>

using namespace std;

Fl_Input* input[2];
Fl_Output* output;
Fl_Button* button[2];
Fl_Box* box;
double a[2];


void adunare(Fl_Widget*, void*)
{       
        string n = input[0]->value();
        string m = input[1]->value();

        if(n.empty() || m.empty()) { 
                box->label("Introduceti numerele"); }
        
        else {
                a[0] = stod(n);
                a[1] = stod(m);
        
                double suma = a[0] + a[1];
        
                output->value(to_string(suma).c_str());
                box->label(""); }
}

void scadere(Fl_Widget*, void*)
{
        string n = input[0]->value();
        string m = input[1]->value();
        
        if(n.empty() || m.empty()) {
                box->label("Introduceti numerele"); }
        
        else {
                a[0] = stod(n);
                a[1] = stod(m);
                
                double diferenta = a[0] - a[1];
        
                output->value(to_string(diferenta).c_str());
                box->label(""); }
}

int main()
{
        Fl_Window window(400, 350, "Calculator");
        
        input[0] = new Fl_Input(75, 50, 50, 50);
        input[1] = new Fl_Input(175, 50, 50, 50);
        
        output = new Fl_Output(275, 50, 75, 50);
        
        box = new Fl_Box(25, 225, 200, 50); // mesaj de warning cand nu sunt introduse numere
        
        button[0] = new Fl_Button(325, 200, 35, 35, "+");
        button[1] = new Fl_Button(325, 250, 35, 35, "-");
        
        button[0]->callback(adunare);
        button[1]->callback(scadere);
        
        window.end();
        window.show();
        
        return Fl::run();
}
