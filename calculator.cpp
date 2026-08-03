#include <iostream>
#include <string>
#include <FL/Fl.H>
#include <FL/Fl_Window.H>
#include <FL/Fl_Button.H>
#include <FL/Fl_Input.H>
#include <FL/Fl_Output.H>


Fl_Input* input[2];
Fl_Output* output;
Fl_Button* button[2];
double a[2];


void adunare(Fl_Widget*, void*)
{
        a[0] = std::stod(input[0]->value());
        a[1] = std::stod(input[1]->value());
        
        double suma = a[0] + a[1];
        
        output->value(std::to_string(suma).c_str());
}

void scadere(Fl_Widget*, void*)
{
        a[0] = std::stod(input[0]->value());
        a[1] = std::stod(input[1]->value());
        
        double diferenta = a[0] - a[1];
        
        output->value(std::to_string(diferenta).c_str());
}

int main()
{
        Fl_Window window(400, 350, "Calculator");
        
        input[0] = new Fl_Input(75, 50, 50, 50);
        input[1] = new Fl_Input(175, 50, 50, 50);
        
        output = new Fl_Output(275, 50, 75, 50);
        
        button[0] = new Fl_Button(325, 200, 35, 35, "+");
        button[1] = new Fl_Button(325, 250, 35, 35, "-");
        
        button[0]->callback(adunare);
        button[1]->callback(scadere);
        
        window.end();
        window.show();
        
        return Fl::run();
}
