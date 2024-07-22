#include <iostream>
#include <QCoreApplication>
#include <QProcessEnvironment>

using namespace std;

int main(int argc, char *argv[]) {
  QCoreApplication a(argc, argv);
  QString path = QProcessEnvironment::systemEnvironment().value("PWD");
  qDebug() << path;

  return a.exec();
}