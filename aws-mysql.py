import mysql.connector, os, sshtunnel, mysql.connector

aws_ip = os.getenv("AWS_IP")
aws_ssh_key = os.getenv("AWS_SSH_KEY")
mysql_password = os.getenv("MYSQL_PASSWORD")

# pass in any mysql query and execute it on running AWS instance
def aws_mysql_conn(query):
    with sshtunnel.SSHTunnelForwarder(ssh_address_or_host=aws_ip, ssh_username="ec2-user", ssh_pkey=aws_ssh_key,
                                      remote_bind_address=('localhost', 3306), ) as tunnel:
        cnx = mysql.connector.MySQLConnection(user='root', password=mysql_password, host='127.0.0.1',
                                              # database='db_name',
                                              port=tunnel.local_bind_port)
        cursor = cnx.cursor()
        cursor.execute(query)
        res = cursor.fetchall()
        print(res)
        cnx.close()

if __name__ == "__main__":
    aws_mysql_conn('show databases')