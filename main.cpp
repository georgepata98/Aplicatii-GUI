#include <FL/Fl.H>
#include <FL/Fl_Window.H>
#include <FL/Fl_Button.H>
#include <FL/Fl_Input.H>
#include <FL/Fl_Box.H>

#include <string>
#include <iostream>

Fl_Input* input;
Fl_Box* output;


void onButtonClick(Fl_Widget*, void*)
{
	std::string nume = input->value();

	if(nume.empty()) { output->label("Introdu un nume!"); }

	else {
		std::string mesaj = "Salut " + nume;
		output->label(mesaj.c_str()); }
}

int main()
{
	Fl_Window window(400, 200, "Aplicatie");

	input = new Fl_Input(120, 30, 200, 30, "Nume:");
	Fl_Button button(150, 80, 100, 35, "Apasa-ma");
	output = new Fl_Box(20, 150, 360, 30, "");

	button.callback(onButtonClick);

	window.end();
	window.show();

	return Fl::run();
}
