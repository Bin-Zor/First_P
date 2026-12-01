# PeopleDesk — lokale Demo / Local demo

1. Install the .NET 10 ASP.NET Core Runtime (not only the .NET desktop runtime): https://dotnet.microsoft.com/download/dotnet/10.0
2. Extract the PeopleDesk-portable artifact to a writable folder.
3. Open a terminal in that folder and run:

       dotnet EmployeeManager.dll --urls http://127.0.0.1:5080

4. Open http://127.0.0.1:5080 in your browser.
5. Stop with Ctrl+C.

Data is stored locally in App_Data/employees.json. Use fictional employee data only. Do not expose this unauthenticated demo to a public network. The package is framework-dependent.
