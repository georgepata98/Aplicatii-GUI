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
	string s1 = input[0]->value();
	string s2 = input[1]->value();
	
	if(s1.empty() || s2.empty()) {
		box->label("Introduceti numere!");
	}
	
	else {
		try {
			a[0] = stod(s1);
			a[1] = stod(s2);
		
			double sum = a[0] + a[1];
		
			output->value(sum);
			box->label("");
		}
		
		catch(const invalid_argument&) {
			box->label("Introduceti numere!");
		}
		
		catch(const out_of_range&) {
			box->label("Numarul este prea mare");
		}
	}
}

void scadere(Fl_Widget*, void*)
{
	string s1 = input[0]->value();
	string s2 = input[1]->value();
	
	if(s1.empty() || s2.empty()) {
		box->label("Introduceti numere!");
	}
	
	else {
		try {
			a[0] = stod(s1);
			a[1] = stod(s2);
		
			double dif = a[0] - a[1];
		
			output->value(dif);
			box->label("");
		}
		
		catch(const invalid_argument&) {
			box->label("Introduceti numere!");
		}
		
		catch(const out_of_range&) {
			box->label("Numarul este prea mare");
		}
	}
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
