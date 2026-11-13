#include<stdio.h>
#define MAX 5
int queue[MAX];
int front=-1;
int rear=-1;
int isEmpty()
{
    return front==-1;
}
void enqueue(int data)
{
    if(rear==MAX-1)
    {
        printf("Queue Full\n");
        return;
    }
    if(front==-1)
        front=0;
    rear++;
    queue[rear]=data;
}
int dequeue()
{
    if(isEmpty())
        return-1;
    return queue[front++];
}
int getFront()
{
    if(isEmpty())
        return-1;
    return queue[front];
}
int main()
{
    enqueue(10);
    enqueue(20);
    enqueue(30);
    printf("Delete:%d\n",dequeue());
    printf("Front:%d\n",getFront());
    return 0;
}