"""Four sensor readings. No trained weights. Both outputs are dimensionless."""
def forward(readings):
    kernel = [2, -1]
    conv = [sum(k * x for k, x in zip(kernel, readings[i:i+2]))
            for i in range(len(readings)-1)]
    response = [max(0, value) for value in conv]
    return response, sum(response)/len(response)

if __name__=='__main__':
    print(forward([2, 1, 4, 3]))
