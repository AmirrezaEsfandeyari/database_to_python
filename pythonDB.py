import sqlite3
import hashlib
import getpass


# print("hello\nyou must first register the admin.")
# adminNameInput = input("please enter admin name :")
# adminPassInput = input("please enter admin password :")


# adminPassInput=input("please enter admin password :")

class User:
    def __init__(self, userID, username, password, role):
        self.userID = userID
        self.username = username
        self.password = password
        self.role = role

    def __str__(self):
        return (
            f"User ID : {self.userID}\n"
            f"Username : {self.username}\n"
            f"Role : {self.role}"
        )


class UserRepository:
    def __init__(self, databaseName):
        self.databaseName = databaseName
        self.createUserTable()

    def connect(self):
        return sqlite3.connect(self.databaseName)

    def createUserTable(self):
        connecting = self.connect()
        cursor = connecting.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
            userID INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """)
        connecting.commit()
        connecting.close()

    def addUser(self, user):
        connecting = self.connect()
        cursor = connecting.cursor()

        cursor.execute("""
            INSERT INTO users(username,password,role)
            VALUES(?,?,?)
        """, (user.username, user.password, user.role))

        connecting.commit()
        connecting.close()

    def findUserByUsername(self, username):
        connecting = self.connect()
        cursor = connecting.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        row = cursor.fetchone()

        connecting.close()

        if row:
            return User(row[0], row[1], row[2], row[3])

        return None

    def login(self, username, password):
        connecting = self.connect()
        cursor = connecting.cursor()

        cursor.execute("""
            SELECT * FROM users
            WHERE username=? AND password=?
        """, (username, password))

        row = cursor.fetchone()
        connecting.close()
        if row:
            return User(row[0], row[1], row[2], row[3])
        return None

    # def login(self, username, password):
    #
    #     connecting = self.connect()
    #     cursor = connecting.cursor()
    #
    #     cursor.execute("""
    #         SELECT * FROM users
    #         WHERE username=?
    #     """, (username,))
    #
    #     row = cursor.fetchone()
    #
    #     connecting.close()
    #
    #     if row:
    #         print("Database Password Hash:", row[2])
    #         print("Entered Password Hash:", password)
    #
    #         if row[2] == password:
    #             return User(row[0], row[1], row[2], row[3])
    #
    #     return None

    def getAdmin(self):
        connecting = self.connect()
        cursor = connecting.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE role = ?",
            ("admin",)
        )
        row = cursor.fetchone()
        connecting.close()
        if row:
            return User(row[0], row[1], row[2], row[3])
        return None


class Student:
    def __init__(self, studentID, firstName, lastName, age, major):
        self.studentID = studentID
        self.firstName = firstName
        self.lastName = lastName
        self.age = age
        self.major = major

    def __str__(self):
        return (f"student ID: {self.studentID}\n"
                f"First Name: {self.firstName}\n"
                f"Last Name: {self.lastName}\n"
                f"Age: {self.age}\n"
                f"Major: {self.major}\n"
                "----------------------------")


class UserService:

    def __init__(self, repository):
        self.repository = repository

    @staticmethod
    def validateUserName(username):
        if not username.strip():
            raise ValueError("username cannot be empty")
        if len(username) <= 4:
            raise ValueError("username must be at least 4 characters")
        if " " in username:
            raise ValueError("username cannot contain spaces")

    @staticmethod
    def validatePassword(password):
        if len(password) < 8:
            raise ValueError("password must be at least 8 characters.")
        if not any(char.isupper() for char in password):
            raise ValueError("password must contain one uppercase letter.")
        if not any(char.islower() for char in password):
            raise ValueError("password must contain one lowercase letter.")
        if not any(char.isdigit() for char in password):
            raise ValueError("password must contain one number")

    @staticmethod
    def validatePasswordConfirm(password, confirm):
        if password != confirm:
            raise ValueError("Passwords do not match.")

    @staticmethod
    def hashPassword(password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username, password):
        self.validateUserName(username)
        self.validatePassword(password)
        password = self.hashPassword(password)
        existingUser = self.repository.findUserByUsername(username)

        if existingUser:
            raise ValueError("username already exists.")

        user = User(None, username, password, "user")

        self.repository.addUser(user)

    def login(self, username, password):

        password = hashlib.sha256(password.encode()).hexdigest()

        user = self.repository.login(username, password)

        if not user:
            raise ValueError("username or password is incorrect.")
        return user

    # def login(self, username, password):
    #
    #     passwordHash = hashlib.sha256(password.encode()).hexdigest()
    #
    #     print("Username:", username)
    #     print("Entered Password Hash:", passwordHash)
    #
    #     user = self.repository.login(username, passwordHash)
    #
    #     if not user:
    #         raise ValueError("username or password is incorrect.")
    #
    #     return user


class StudentRepository:
    def __init__(self, databaseName="Shamsipoor.db"):
        self.databaseName = databaseName
        self.createTable()

    def connect(self):
        return sqlite3.connect(self.databaseName)

    def createTable(self):
        connecting = self.connect()
        cursor = connecting.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                studentID INTEGER PRIMARY KEY AUTOINCREMENT,
                firstName TEXT NOT NULL,
                lastName TEXT NOT NULL,
                age INTEGER NOT NULL,
                major TEXT NOT NULL
            )
        """)
        connecting.commit()
        connecting.close()

    def addStudent(self, student):
        connecting = self.connect()
        cursor = connecting.cursor()
        cursor.execute("""
            INSERT INTO students (firstName, lastName,age, major)
            VALUES (?, ?, ?, ?)
        """, (student.firstName, student.lastName, student.age, student.major))
        connecting.commit()
        connecting.close()

    def getAllStudents(self):
        connecting = self.connect()
        cursor = connecting.cursor()
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        connecting.close()

        students = []
        for row in rows:
            students.append(Student(row[0], row[1], row[2], row[3], row[4]))
        return students

    def getStudentByID(self, studentID):
        connecting = self.connect()
        cursor = connecting.cursor()
        cursor.execute("SELECT * FROM students WHERE studentID = ?", (studentID,))
        row = cursor.fetchone()
        connecting.close()

        if row:
            return Student(row[0], row[1], row[2], row[3], row[4])
        else:
            return None

    def updateStudent(self, student):
        connecting = self.connect()
        cursor = connecting.cursor()
        cursor.execute("""
            UPDATE students
            SET firstName = ?, lastName = ? , age = ?, major = ?
            WHERE studentID = ?
        """, (student.firstName, student.lastName, student.age, student.major, student.studentID))
        connecting.commit()
        connecting.close()

    def deleteStudent(self, studentID):
        connecting = self.connect()
        cursor = connecting.cursor()
        cursor.execute("DELETE FROM students WHERE studentID = ?", (studentID,))
        connecting.commit()
        connecting.close()


class StudentService:
    def __init__(self, repository):
        self.repository = repository

    def addStudent(self, firstName, lastName, age, major):
        if not firstName.strip():
            raise ValueError("Name Cannot Be Empty")
        if not lastName.strip():
            raise ValueError("Family Cannot Be Empty")
        if age <= 10:
            raise ValueError("Age must Be Greater Than zero (age>10!!!)")
        if not major.strip():
            raise ValueError("Major Cannot Be Empty")

        student = Student(studentID=None, firstName=firstName, lastName=lastName, age=age, major=major)
        # student = Student(studentID, firstName, lastName, age, major)
        self.repository.addStudent(student)

    def showAllStudents(self):
        return self.repository.getAllStudents()

    def searchStudent(self, studentID):
        student = self.repository.getStudentByID(studentID)
        if not student:
            raise ValueError("Student not Found")
        return student

    def editStudent(self, studentID, firstName, lastName, age, major):
        if not firstName.strip():
            raise ValueError("Name Cannot Be Empty")
        if not lastName.strip():
            raise ValueError("Family cannot Be Empty")
        if age <= 10:
            raise ValueError("Age Must Be Greater Than zero (age>10!!!)")
        if not major.strip():
            raise ValueError("Major Cannot Be Empty")

        existingStudent = self.repository.getStudentByID(studentID)

        if not existingStudent:
            raise ValueError("Student not Found")
        else:
            student = Student(studentID, firstName, lastName, age, major)
            self.repository.updateStudent(student)

    def removeStudent(self, studentID):
        student = self.repository.getStudentByID(studentID)
        if not student:
            raise ValueError("Student not Found")
        self.repository.deleteStudent(studentID)


def welcomeMenu():
    print("\n========== Welcome ==========")
    print("1. Login")
    print("2. Sign Up")
    print("3. Exit")


def signUp(userService):
    print("\n===== Sign Up =====")
    username = input("Username : ")
    password = input("Password : ")
    confirmPassword = input("Confirm Password : ")

    if password != confirmPassword:
        print("Passwords do not match.")
        return

    try:

        userService.register(username, password)

        print("Account created successfully.")

    except ValueError as ve:

        print(ve)


def login(userService):
    print("\n===== Login =====")
    maxAttempts = 3
    attempts = 0
    while attempts<maxAttempts:
        username = input("Username : ")
        password = input("Password : ")
        try:
            user = userService.login(username, password)
            print(f"\nWelcome {user.username}")
            return user
        except ValueError as ve:
            attempts += 1
            print(ve)
            extant = maxAttempts - attempts
            if extant>0:
                print(f"attempts extant: {extant}")
    print("\nToo many failed login attempts.")
    return None

# def login(userService):
#
#     print("\n===== Login =====")
#
#     username = input("Username : ")
#     print("Username received.")
#
#     password = input("Password : ")
#     print("Password received.")
#
#     try:
#         user = userService.login(username, password)
#
#         print(f"\nWelcome {user.username}")
#
#         return user
#
#     except ValueError as ve:
#         print(ve)
#         return None
#



# def login(userService):
#
#     print("\n===== Login =====")
#
#     username = input("Username : ")
#     print("DEBUG 1 - username received")
#
#     password = input("Password : ")
#     print("DEBUG 2 - password received")
#
#     print("DEBUG 3 - calling userService.login")
#
#     try:
#         user = userService.login(username, password)
#
#         print("DEBUG 4 - login successful")
#         print(f"\nWelcome {user.username}")
#
#         return user
#
#     except ValueError as ve:
#         print("DEBUG 5 - login failed")
#         print(ve)
#
#         return None


def showMenu():
    print("\n*=*=*=> Student Management System <=*=*=*")
    print("1. Add Student")
    print("2. Show All Students")
    print("3. Search Student by ID")
    print("4. Edit Student")
    print("5. Delete Student")
    print("6. Exit")


def getDatabaseName():
    while True:

        dataBaseName = input("Enter Database Name : ").strip()

        if dataBaseName:
            if not dataBaseName.endswith(".db"):
                dataBaseName += ".db"
            return dataBaseName
        print("Database name cannot be empty.")


def adminMenu(service):
    while True:

        showMenu()

        choice = input("\nEnter Choice : ")
        print("----------------------------")

        try:

            if choice == "1":
                firstName = input("Name : ")
                lastName = input("Family : ")
                age = int(input("Age : "))
                major = input("Major : ")

                service.addStudent(
                    firstName,
                    lastName,
                    age,
                    major
                )

                print("----------------------------\nStudent Added Successfully.")

            elif choice == "2":
                students = service.showAllStudents()
                if not students:
                    print("----------------------------\nNo Students Found.")
                else:
                    for student in students:
                        print(student)

            elif choice == "3":
                studentID = int(input("Student ID : "))
                print("----------------------------")
                student = service.searchStudent(studentID)
                print(student)

            elif choice == "4":
                studentID = int(input("Student ID : "))
                firstName = input("New Name : ")
                lastName = input("New Family : ")
                age = int(input("New Age : "))
                major = input("New Major : ")

                service.editStudent(
                    studentID,
                    firstName,
                    lastName,
                    age,
                    major
                )
                print("----------------------------\nStudent Updated.")

            elif choice == "5":
                studentID = int(input("Student ID : "))
                service.removeStudent(studentID)
                print("----------------------------\nStudent Deleted.")

            elif choice == "6":
                break
            else:

                print("Invalid Choice.")

        except Exception as ve:

            print(ve)


def userMenu(service):
    while True:

        print("\n===== User Menu =====")
        print("1.Show Students")
        print("2.Search Student")
        print("3.Logout")
        choice = input("Choice : ")

        try:

            if choice == "1":

                students = service.showAllStudents()

                if not students:

                    print("----------------------------\nNo Students.")

                else:

                    for student in students:
                        print(student)

            elif choice == "2":

                studentID = int(input("Student ID : "))

                student = service.searchStudent(studentID)

                print(student)

            elif choice == "3":

                break

            else:

                print("Invalid Choice.")

        except Exception as ex:

            print(ex)


def createFirstAdmin(userRepo):
    admin = userRepo.getAdmin()
    if admin is not None:
        return
    while True:
        print("====================((first admin))====================")
        try:
            userName = input("admin userName :").strip()
            password = input("admin password :")
            confirm = input("Confirm Password : ")
            UserService.validateUserName(userName)
            UserService.validatePassword(password)
            UserService.validatePasswordConfirm(password, confirm)
            passHash = UserService.hashPassword(password)
            admin = User(None, userName, passHash, "admin")
            userRepo.addUser(admin)
            print("\nFirst Admin Created Successfully.\n")
            break
        except Exception as ve:
            print(ve)


def main():
    dataBaseName = getDatabaseName()
    repo = StudentRepository(dataBaseName)  # "Shamsipoor"
    userRepo = UserRepository(dataBaseName)
    createFirstAdmin(userRepo)
    userService = UserService(userRepo)
    service = StudentService(repo)

    createFirstAdmin(userRepo)

    # adminPassword = hashlib.sha256(
    #     adminPassInput.encode()
    # ).hexdigest()
    # adminPassword=hashlib.sha256(
    #     "829".encode()
    # ).hexdigest()
    # admin = userRepo.findUserByUsername("amir")
    # admin = userRepo.findUserByUsername(adminNameInput)
    #
    # if admin is None:
    #     userRepo.addUser(
    #
    #         User(
    #
    #             None,
    #
    #             # "amir",
    #             adminNameInput,
    #
    #             adminPassword,
    #
    #             "admin"
    #
    #         )
    #
    #     )
    while True:

        welcomeMenu()

        choice = input("\nEnter Choice : ")
        print("----------------------------")

        try:

            if choice == "1":

                currentUser = login(userService)
                if currentUser is None:
                    continue

                if currentUser.role == "admin":
                    adminMenu(service)
                else:
                    userMenu(service)

            elif choice == "2":

                signUp(userService)

            elif choice == "3":

                break

            else:

                print("Invalid Choice.")

        except Exception as ve:

            print(ve)


if __name__ == "__main__":
    main()
