#include <QApplication>
#include <QLabel>
#include <QString>

int main(int argc, char *argv[])
{
    QApplication app(argc, argv);
    QLabel* label = new QLabel();
    QString text = QString::fromStdString("Hello, Qt!");
    label->setText(text);
    label->show();
    app.exec();
    return 0;
}